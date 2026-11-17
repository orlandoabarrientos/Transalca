from config.validation import scalar_text
from flask import Blueprint, request, jsonify, session
from model.scoped import scoped
from model.mechanic_model import MechanicModel

from config.validation import ValidationError, normalize_cedula
from config.uploads import has_allowed_content
from werkzeug.utils import secure_filename
import os
import time

mechanic_bp = Blueprint('mechanics', __name__)
model = scoped(MechanicModel)

ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}


def _save_photo(file, cedula):
    if not file or not file.filename:
        return None, None
    ext = file.filename.rsplit('.', 1)[-1].lower() if '.' in file.filename else ''
    if ext not in ALLOWED_IMAGE_EXTENSIONS or file.mimetype not in {'image/png', 'image/jpeg', 'image/webp'}:
        return None, 'El archivo debe ser una imagen png, jpg, jpeg o webp.'
    if not has_allowed_content(file):
        return None, 'El contenido del archivo no corresponde a una imagen valida.'
    filename = secure_filename(f"mec_{cedula.replace('-', '')}_{int(time.time() * 1000)}.{ext}")
    path = os.path.join('public', 'assets', 'profile_pics', filename)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    file.save(path)
    return filename, None


@mechanic_bp.route('/', methods=['GET'])
def get_all():
    try:
        return jsonify({"status": "success", "data": model.ejecutar("get_all")})
    except Exception:
        return jsonify({"status": "error", "message": "No se pudieron cargar los mecanicos."}), 500


@mechanic_bp.route('/check-unique', methods=['POST'])
def check_unique():
    try:
        payload = request.get_json(silent=True) or {}
        errors = {}
        cedula, _, _ = normalize_cedula(errors, {'cedula': payload.get('value', '')})
        exclude = scalar_text(payload.get('exclude'))
        if errors:
            return jsonify({"status": "error", "message": errors.get('cedula')}), 400
        return jsonify({"status": "success", "exists": model.ejecutar("cedula_exists", cedula, exclude)})
    except Exception:
        return jsonify({"status": "error", "message": "No se pudo validar la cedula."}), 500


@mechanic_bp.route('/<path:cedula>', methods=['GET'])
def get_one(cedula):
    try:
        item = model.ejecutar("get_by_cedula", cedula)
        if item:
            return jsonify({"status": "success", "data": item})
        return jsonify({"status": "error", "message": "Mecanico no encontrado."}), 404
    except Exception:
        return jsonify({"status": "error", "message": "No se pudo cargar el mecanico."}), 500


@mechanic_bp.route('/history/<path:cedula>', methods=['GET'])
def get_history(cedula):
    try:
        return jsonify({"status": "success", "data": model.ejecutar("get_service_history", cedula)})
    except Exception:
        return jsonify({"status": "error", "message": "No se pudo cargar el historial."}), 500


@mechanic_bp.route('/', methods=['POST'])
def create():
    try:
        if 'user_id' not in session:
            return jsonify({"status": "error", "message": "No autorizado."}), 401
        data = request.form.to_dict()
        clean = model.ejecutar("validate", data)
        filename, file_error = _save_photo(request.files.get('foto_perfil'), clean['cedula'])
        if file_error:
            return jsonify({"status": "error", "message": file_error, "errors": {"foto_perfil": file_error}}), 400
        if filename:
            data['foto_perfil'] = filename
        elif str(data.get('foto_perfil_remove') or '').strip() == '1':
            data['foto_perfil'] = 'default.png'
        cedula = model.ejecutar("create", data)
        return jsonify({"status": "success", "message": "Mecanico registrado correctamente.", "cedula": cedula})
    except ValidationError as e:
        return jsonify({"status": "error", "message": e.message, "errors": e.errors}), 400
    except Exception:
        return jsonify({"status": "error", "message": "No se pudo registrar el mecanico."}), 500


@mechanic_bp.route('/update', methods=['PUT'])
def update():
    try:
        if 'user_id' not in session:
            return jsonify({"status": "error", "message": "No autorizado."}), 401
        raw = request.form.to_dict()
        clean = model.ejecutar("validate", raw)
        old_cedula = str(raw.get('old_cedula') or '').strip()
        if old_cedula and not model.ejecutar("get_by_cedula", old_cedula):
            return jsonify({"status": "error", "message": "Mecanico no encontrado."}), 404
        filename, file_error = _save_photo(request.files.get('foto_perfil'), clean['cedula'])
        if file_error:
            return jsonify({"status": "error", "message": file_error, "errors": {"foto_perfil": file_error}}), 400
        if filename:
            raw['foto_perfil'] = filename
        elif str(raw.get('foto_perfil_remove') or '').strip() == '1':
            raw['foto_perfil'] = 'default.png'
        model.ejecutar("update_mechanic", raw.get('old_cedula', ''), raw)
        return jsonify({"status": "success", "message": "Mecanico modificado correctamente."})
    except ValidationError as e:
        return jsonify({"status": "error", "message": e.message, "errors": e.errors}), 400
    except Exception:
        return jsonify({"status": "error", "message": "No se pudo modificar el mecanico."}), 500


@mechanic_bp.route('/delete', methods=['DELETE'])
def delete():
    try:
        if 'user_id' not in session:
            return jsonify({"status": "error", "message": "No autorizado."}), 401
        data = request.get_json() or {}
        cedula = str(data.get('cedula') or '').strip()
        if not cedula:
            return jsonify({"status": "error", "message": "Debe indicar la cedula del mecanico."}), 400
        if not model.ejecutar("get_by_cedula", cedula):
            return jsonify({"status": "error", "message": "Mecanico no encontrado."}), 404
        model.ejecutar("soft_delete", cedula)

        return jsonify({"status": "success", "message": "Mecanico eliminado correctamente.", "estado": 0})
    except Exception:
        return jsonify({"status": "error", "message": "No se pudo cambiar el estado del mecanico."}), 500
