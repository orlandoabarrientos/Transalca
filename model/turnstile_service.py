import logging
import threading
import time
from urllib.parse import urlparse

import requests

from config import config

logger = logging.getLogger(__name__)

TOKEN_FIELDS = ("cf_turnstile_response", "cf-turnstile-response", "captcha")
MISSING_MESSAGE = "Complete la verificacion de seguridad (captcha)."
INVALID_MESSAGE = "No se pudo verificar el captcha. Intentelo nuevamente."
BUSY_MESSAGE = "Demasiados intentos. Espere unos minutos e intentelo nuevamente."

EXPECTED_ACTION = "login"
MAX_TOKEN_LENGTH = 2048
MAX_RESPONSE_BYTES = 16384
VERIFY_TIMEOUT = 5
PROBE_TIMEOUT = 4
HEALTHY_CACHE_SECONDS = 30
OUTAGE_SECONDS = 60
OUTAGE_CODES = {"internal-error"}

OK = "ok"
DEGRADED = "degraded"
MISSING = "missing"
INVALID = "invalid"
LIMITED = "limited"

VERIFY_PER_IP = (20, 300)
DEGRADED_PER_IP = (5, 900)
DEGRADED_GLOBAL = (60, 60)


class _Window:

    def __init__(self, limit, seconds, max_keys=50000):
        self.limit = limit
        self.seconds = seconds
        self.max_keys = max_keys
        self._events = {}
        self._lock = threading.Lock()

    def hit(self, key):
        now = time.monotonic()
        with self._lock:
            if len(self._events) > self.max_keys:
                self._purge(now)
            events = [t for t in self._events.get(key, ()) if now - t < self.seconds]
            if len(events) >= self.limit:
                self._events[key] = events
                return False
            events.append(now)
            self._events[key] = events
            return True

    def _purge(self, now):
        for key in list(self._events):
            events = [t for t in self._events[key] if now - t < self.seconds]
            if events:
                self._events[key] = events
            else:
                del self._events[key]

    def clear(self):
        with self._lock:
            self._events.clear()


class _Health:

    def __init__(self):
        self.state = "unknown"
        self.checked_at = 0.0
        self._lock = threading.Lock()

    def mark(self, state):
        with self._lock:
            if state == "down" and self.state != "down":
                logger.warning("Turnstile: Cloudflare no responde; login sin captcha por %ss.", OUTAGE_SECONDS)
            elif state == "up" and self.state == "down":
                logger.warning("Turnstile: Cloudflare respondio de nuevo; el captcha vuelve a ser obligatorio.")
            self.state = state
            self.checked_at = time.monotonic()

    def fresh_state(self):
        age = time.monotonic() - self.checked_at
        if self.state == "up" and age < HEALTHY_CACHE_SECONDS:
            return "up"
        if self.state == "down" and age < OUTAGE_SECONDS:
            return "down"
        return None

    def reset(self):
        with self._lock:
            self.state = "unknown"
            self.checked_at = 0.0


_health = _Health()
_probe_lock = threading.Lock()
_verify_limit = _Window(*VERIFY_PER_IP)
_degraded_ip_limit = _Window(*DEGRADED_PER_IP)
_degraded_global_limit = _Window(*DEGRADED_GLOBAL)


def reset_state():
    _health.reset()
    _verify_limit.clear()
    _degraded_ip_limit.clear()
    _degraded_global_limit.clear()


def is_enabled():
    return bool(config.TURNSTILE_ENABLED and config.TURNSTILE_SITE_KEY and config.TURNSTILE_SECRET_KEY)


def public_config():
    enabled = is_enabled()
    return {"enabled": enabled, "site_key": config.TURNSTILE_SITE_KEY if enabled else ""}


def token_from(data):
    if not isinstance(data, dict):
        return ""
    for field in TOKEN_FIELDS:
        value = data.get(field)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return ""


def allowed_hostnames():
    hosts = set()
    for origin in set(config.ALLOWED_ORIGINS) | {config.APP_BASE_URL}:
        host = urlparse(origin).hostname
        if host:
            hosts.add(host.lower())
    for host in getattr(config, "TURNSTILE_HOSTNAMES", ()) or ():
        if host:
            hosts.add(host.strip().lower())
    return hosts


def _siteverify(token, remote_ip=None, timeout=VERIFY_TIMEOUT):
    payload = {"secret": config.TURNSTILE_SECRET_KEY, "response": token}
    if remote_ip:
        payload["remoteip"] = remote_ip
    try:
        response = requests.post(config.TURNSTILE_VERIFY_URL, data=payload, timeout=timeout)
    except requests.RequestException as exc:
        return None, f"red: {type(exc).__name__}"
    status = getattr(response, "status_code", 200)
    if isinstance(status, int) and status >= 500:
        return None, f"http {status}"
    content = getattr(response, "content", b"")
    if isinstance(content, (bytes, str)) and len(content) > MAX_RESPONSE_BYTES:
        return None, "respuesta demasiado grande"
    try:
        result = response.json()
    except ValueError:
        return None, "respuesta no es JSON"
    if not isinstance(result, dict):
        return None, "respuesta no es objeto"
    codes = result.get("error-codes") or []
    if not isinstance(codes, list):
        codes = [str(codes)]
    if OUTAGE_CODES.intersection(map(str, codes)):
        return None, "internal-error"
    return result, None


def _probe():
    result, failure = _siteverify("health-check-transalca", timeout=PROBE_TIMEOUT)
    if failure:
        logger.warning("Turnstile: comprobacion de salud fallida (%s).", failure)
        return "down"
    return "up"


def cloudflare_status(force=False):
    if not force:
        state = _health.fresh_state()
        if state:
            return state
    if not _probe_lock.acquire(blocking=False):
        return _health.fresh_state() or "up"
    try:
        state = _probe()
        _health.mark(state)
        return state
    finally:
        _probe_lock.release()


def _result_is_valid(result):
    if result.get("success") is not True:
        return False, list(result.get("error-codes") or ["invalid-input-response"])
    hostname = str(result.get("hostname") or "").lower()
    if hostname not in allowed_hostnames():
        return False, ["hostname-mismatch"]
    action = result.get("action")
    if action not in (None, "", EXPECTED_ACTION):
        return False, ["action-mismatch"]
    return True, []


def check(token, remote_ip=None):
    if not token:
        if cloudflare_status() == "down":
            return DEGRADED, ["cloudflare-down"]
        return MISSING, ["missing-input-response"]
    if not isinstance(token, str) or len(token) > MAX_TOKEN_LENGTH:
        return INVALID, ["invalid-input-response"]
    if not _verify_limit.hit(remote_ip or "unknown"):
        return LIMITED, ["rate-limited"]
    if _health.fresh_state() == "down":
        return DEGRADED, ["cloudflare-down"]
    result, failure = _siteverify(token, remote_ip)
    if failure:
        if cloudflare_status(force=True) == "down":
            return DEGRADED, ["cloudflare-down"]
        return INVALID, ["internal-error"]
    _health.mark("up")
    valid, codes = _result_is_valid(result)
    return (OK, []) if valid else (INVALID, codes)


def allow_degraded(remote_ip):
    if not _degraded_ip_limit.hit(remote_ip or "unknown"):
        return False
    return _degraded_global_limit.hit("global")


def verify(token, remote_ip=None):
    if not token or not isinstance(token, str) or len(token) > MAX_TOKEN_LENGTH:
        return False, ["missing-input-response"]
    result, failure = _siteverify(token, remote_ip)
    if failure:
        return False, ["internal-error"]
    return _result_is_valid(result)
