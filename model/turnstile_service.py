import requests

from config import config

TOKEN_FIELDS = ("cf_turnstile_response", "cf-turnstile-response", "captcha")
MISSING_MESSAGE = "Complete la verificacion de seguridad (captcha)."
INVALID_MESSAGE = "No se pudo verificar el captcha. Intentelo nuevamente."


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


def verify(token, remote_ip=None):
    if not token or len(token) > 2048:
        return False, ["missing-input-response"]
    payload = {"secret": config.TURNSTILE_SECRET_KEY, "response": token}
    if remote_ip:
        payload["remoteip"] = remote_ip
    try:
        response = requests.post(config.TURNSTILE_VERIFY_URL, data=payload, timeout=8)
        result = response.json()
    except (requests.RequestException, ValueError):
        return False, ["internal-error"]
    if not isinstance(result, dict):
        return False, ["internal-error"]
    return bool(result.get("success")), list(result.get("error-codes") or [])
