from datetime import date, datetime, time as dt_time, timedelta
from flask import Flask, Request, session, request, redirect, jsonify, g
from flask.json.provider import DefaultJSONProvider
import json
import os
import sys
import logging
import re
import secrets
import uuid
from werkzeug.exceptions import HTTPException
from werkzeug.serving import WSGIRequestHandler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.config import (
    ALLOWED_ORIGINS,
    APP_DEBUG,
    APP_HOST,
    APP_PORT,
    SECRET_KEY,
    SESSION_COOKIE_SAMESITE,
    SESSION_COOKIE_SECURE,
)
from config.validation import ValidationError
from routes import register_routes
from controller._access import authorize
from model.bcv_sync_model import start_bcv_auto_sync_scheduler
from model.vehicle_log_model import start_bitacora_scheduler
from model.backup_model import start_backup_scheduler
from model.credit_model import start_credit_sync_scheduler

MAX_CONTENT_LENGTH = 16 * 1024 * 1024
MAX_DRAIN_BYTES = 64 * 1024 * 1024
WRITE_METHODS = ('POST', 'PUT', 'PATCH', 'DELETE')


class SafeJsonRequest(Request):
    def on_json_loading_failed(self, e):
        return None

    def get_json(self, *args, **kwargs):
        data = super().get_json(*args, **kwargs)
        return data if isinstance(data, dict) else None


class LocalTimeJSONProvider(DefaultJSONProvider):
    @staticmethod
    def default(o):
        if isinstance(o, datetime):
            return o.isoformat(timespec='seconds')
        if isinstance(o, date):
            return o.isoformat()
        if isinstance(o, dt_time):
            return o.isoformat(timespec='seconds')
        if isinstance(o, timedelta):
            total = int(o.total_seconds())
            sign = '-' if total < 0 else ''
            total = abs(total)
            return f"{sign}{total // 3600:02d}:{(total % 3600) // 60:02d}:{total % 60:02d}"
        return DefaultJSONProvider.default(o)


app = Flask(__name__, static_folder='public', template_folder='views')
app.json = LocalTimeJSONProvider(app)
app.request_class = SafeJsonRequest
app.secret_key = SECRET_KEY
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = SESSION_COOKIE_SAMESITE
app.config['SESSION_COOKIE_SECURE'] = SESSION_COOKIE_SECURE

logger = logging.getLogger(__name__)
WSGIRequestHandler.server_version = "Transalca"
WSGIRequestHandler.sys_version = ""


def _send_response_single_server_header(self, code, message=None):
    self.log_request(code)
    self.send_response_only(code, message)
    self.send_header('Date', self.date_time_string())


WSGIRequestHandler.send_response = _send_response_single_server_header

register_routes(app)


PUBLIC_API_PREFIXES = (
    '/api/products/active',
    '/api/categories/active',
    '/api/sucursales/active',
    '/api/services/active',
    '/api/rates',
    '/api/asistente',
)


SECURITY_HEADERS = {
    'X-Frame-Options': 'DENY',
    'X-Content-Type-Options': 'nosniff',
    'Referrer-Policy': 'strict-origin-when-cross-origin',
    'Permissions-Policy': 'camera=(self), microphone=(), geolocation=(), payment=(), usb=(), fullscreen=(self)',
}


def _same_origin():
    scheme = request.headers.get('X-Forwarded-Proto', request.scheme)
    return f"{scheme}://{request.host}".rstrip("/")


def _allowed_origin(origin):
    if not origin:
        return None
    origin = origin.rstrip("/")
    if origin == _same_origin() or origin in ALLOWED_ORIGINS:
        return origin
    return None


LIBRARY_STYLE_HASHES = " ".join([
    "'sha256-F8cu7BKRl4BoblXMReCG+tDSra+yGY8oApi037xhk/8='",
    "'sha256-47DEQpj8HBSa+/TImW+5JCeuQeRkm5NMpJWZG3hSuFU='",
])


TURNSTILE_ORIGIN = "https://challenges.cloudflare.com"


def _content_security_policy(nonce):
    return "; ".join([
        "default-src 'self'",
        "base-uri 'self'",
        "object-src 'none'",
        "frame-ancestors 'none'",
        "form-action 'self'",
        "img-src 'self' data: blob:",
        "font-src 'self' data:",
        "connect-src 'self'",
        f"script-src 'self' 'nonce-{nonce}' {TURNSTILE_ORIGIN}",
        f"frame-src {TURNSTILE_ORIGIN}",
        "script-src-attr 'unsafe-inline'",
        f"style-src-elem 'self' 'nonce-{nonce}' {LIBRARY_STYLE_HASHES}",
        "style-src-attr 'unsafe-inline'",
        "manifest-src 'self'",
    ])


def _apply_html_nonce(response, nonce):
    content_type = response.headers.get('Content-Type', '')
    if 'text/html' not in content_type.lower():
        return response
    if response.direct_passthrough:
        response.direct_passthrough = False
    try:
        body = response.get_data(as_text=True)
    except RuntimeError:
        return response
    body = re.sub(r'<script(?![^>]*\bnonce=)', f'<script nonce="{nonce}"', body, flags=re.IGNORECASE)
    body = re.sub(r'<style(?![^>]*\bnonce=)', f'<style nonce="{nonce}"', body, flags=re.IGNORECASE)
    response.set_data(body)
    response.headers['Content-Length'] = str(len(response.get_data()))
    return response


def _error_response(status_code, message, error_id=None):
    payload = {"status": "error", "message": message}
    if error_id:
        payload["error_id"] = error_id
    return jsonify(payload), status_code


def _is_public_api_path(path):
    return any(path == p or path.startswith(p + '/') for p in PUBLIC_API_PREFIXES)


def _drain_request_body(length):
    stream = request.environ.get('wsgi.input')
    if stream is None or length > MAX_DRAIN_BYTES:
        return
    remaining = length
    try:
        while remaining > 0:
            chunk = stream.read(min(remaining, 1024 * 1024))
            if not chunk:
                break
            remaining -= len(chunk)
    except Exception:
        return


def _guard_request_body():
    if request.method not in WRITE_METHODS:
        return None
    length = request.content_length or 0
    if length > MAX_CONTENT_LENGTH:
        _drain_request_body(length)
        return _error_response(413, "El cuerpo de la solicitud supera el tamano permitido.")
    path = request.path or ''
    if not (path.startswith('/api/') or path.startswith('/auth/')) or path.startswith('/api/asistente'):
        return None
    if not request.is_json:
        return None
    raw = request.get_data(cache=True)
    if not raw or not raw.strip():
        return None
    try:
        parsed = json.loads(raw)
    except (ValueError, UnicodeDecodeError):
        return _error_response(400, "El cuerpo de la solicitud no es un JSON valido.")
    if not isinstance(parsed, dict):
        return _error_response(400, "El cuerpo de la solicitud debe ser un objeto JSON.")
    return None


PAGE_PREFIXES = ('/admin/', '/client/', '/auth/', '/components/')
NO_STORE_PREFIXES = ('/public/', '/components/', '/admin/', '/client/', '/auth/', '/api/', '/componente_ia/')


def _is_page_request(path):
    return path in ('/', '/scanner') or path.startswith(PAGE_PREFIXES)


@app.before_request
def guard_public_access():
    g.csp_nonce = secrets.token_urlsafe(16)
    if _is_page_request(request.path or ''):
        request.environ.pop('HTTP_IF_NONE_MATCH', None)
        request.environ.pop('HTTP_IF_MODIFIED_SINCE', None)
    origin = request.headers.get('Origin')
    if origin and not _allowed_origin(origin):
        return jsonify({"status": "error", "message": "Origen no autorizado."}), 403
    if request.method == 'OPTIONS':
        return ('', 204)

    body_error = _guard_request_body()
    if body_error:
        return body_error

    if request.path.startswith('/api/'):
        if 'user_id' not in session:
            if _is_public_api_path(request.path):
                return None
            return jsonify({"status": "error", "message": "Debe iniciar sesion."}), 401
        return authorize(request.endpoint)
    return None


@app.errorhandler(400)
def bad_request(e):
    return _error_response(400, "Solicitud invalida.")


@app.errorhandler(401)
def unauthorized(e):
    return _error_response(401, "Debe iniciar sesion.")


@app.errorhandler(403)
def forbidden(e):
    return _error_response(403, "No autorizado.")


@app.errorhandler(404)
def not_found(e):
    if (
        request.path.startswith('/api/')
        or request.path.startswith('/auth/')
        or request.path.startswith('/public/')
        or request.path.startswith('/components/')
        or request.path.startswith('/componente_ia/')
    ):
        return _error_response(404, "Ruta no encontrada.")
    return redirect('/client/home')


@app.errorhandler(405)
def method_not_allowed(e):
    return _error_response(405, "Metodo no permitido.")


@app.errorhandler(413)
def payload_too_large(e):
    return _error_response(413, "El cuerpo de la solicitud supera el tamano permitido.")


@app.errorhandler(415)
def unsupported_media_type(e):
    return _error_response(415, "Tipo de contenido no soportado.")


@app.errorhandler(ValidationError)
def handle_validation_error(e):
    return jsonify({"status": "error", "message": e.message, "errors": e.errors}), 400


@app.errorhandler(Exception)
def server_error(e):
    if isinstance(e, HTTPException):
        return e
    error_id = uuid.uuid4().hex[:12]
    logger.exception("Error interno no controlado. id=%s", error_id)
    return _error_response(500, "Error interno del servidor.", error_id)


@app.after_request
def apply_response_headers(response):
    nonce = getattr(g, 'csp_nonce', secrets.token_urlsafe(16))
    _apply_html_nonce(response, nonce)
    response.headers['Content-Security-Policy'] = _content_security_policy(nonce)
    for key, value in SECURITY_HEADERS.items():
        response.headers[key] = value
    response.headers['Server'] = 'Transalca'
    if request.is_secure:
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'

    origin = _allowed_origin(request.headers.get('Origin'))
    if origin:
        response.headers['Access-Control-Allow-Origin'] = origin
        response.headers['Vary'] = 'Origin, Cookie' if response.headers.get('Vary') else 'Origin'
        response.headers['Access-Control-Allow-Credentials'] = 'true'
        response.headers['Access-Control-Allow-Headers'] = 'Content-Type, X-Requested-With'
        response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'

    path = request.path or ''
    is_html = 'text/html' in (response.headers.get('Content-Type') or '').lower()
    if not is_html and path.startswith(('/public/fonts/', '/public/bootstrap/', '/public/jquery/', '/public/select2/', '/public/sweetalert2/', '/public/qrcode/', '/public/img/', '/public/assets/')):
        response.headers['Cache-Control'] = 'private, max-age=3600'
    elif not is_html and path.startswith(('/public/css/', '/public/js/')):
        response.headers['Cache-Control'] = 'private, max-age=300'
    elif is_html or _is_page_request(path) or path.startswith(NO_STORE_PREFIXES):
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
    if is_html:
        response.headers.pop('ETag', None)
        response.headers.pop('Last-Modified', None)
    return response


BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def ensure_runtime_folders():
    for folder in ('public/assets/profile_pics', 'public/assets/images', 'public/assets/icons',
                   'public/assets/comprobantes', 'respaldos'):
        os.makedirs(os.path.join(BASE_DIR, folder), exist_ok=True)


def start_background_jobs():
    ensure_runtime_folders()
    start_bcv_auto_sync_scheduler()
    start_bitacora_scheduler()
    start_backup_scheduler()
    start_credit_sync_scheduler()


if __name__ == '__main__':
    ensure_runtime_folders()
    if os.environ.get('WERKZEUG_RUN_MAIN') == 'true' or not APP_DEBUG:
        start_background_jobs()
    app.run(debug=APP_DEBUG, host=APP_HOST, port=APP_PORT)
