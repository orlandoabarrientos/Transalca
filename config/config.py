import os
import secrets

_ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load_env_file(path):
    try:
        with open(path, encoding="utf-8") as handle:
            lines = handle.read().splitlines()
    except OSError:
        return
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


_load_env_file(os.path.join(_ROOT_DIR, ".env"))


def _env_int(name, default):
    try:
        return int(os.getenv(name, str(default)))
    except (TypeError, ValueError):
        return default


def _env_bool(name, default=False):
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


DB_CONFIG_MANTENIMIENTO = {
    "host": os.getenv("DB_MANTENIMIENTO_HOST", "127.0.0.1"),
    "port": _env_int("DB_MANTENIMIENTO_PORT", 3306),
    "user": os.getenv("DB_MANTENIMIENTO_USER", "root"),
    "password": os.getenv("DB_MANTENIMIENTO_PASSWORD", ""),
    "database": os.getenv("DB_MANTENIMIENTO_NAME", "db_mantenimiento"),
    "charset": os.getenv("DB_MANTENIMIENTO_CHARSET", "utf8mb4")
}

DB_CONFIG_TRANSALCA = {
    "host": os.getenv("DB_TRANSALCA_HOST", "127.0.0.1"),
    "port": _env_int("DB_TRANSALCA_PORT", 3306),
    "user": os.getenv("DB_TRANSALCA_USER", "root"),
    "password": os.getenv("DB_TRANSALCA_PASSWORD", ""),
    "database": os.getenv("DB_TRANSALCA_NAME", "db_transalca"),
    "charset": os.getenv("DB_TRANSALCA_CHARSET", "utf8mb4")
}

SECRET_KEY = os.environ.get("TRANSALCA_SECRET_KEY") or secrets.token_urlsafe(32)
UPLOAD_FOLDER = os.getenv("TRANSALCA_UPLOAD_FOLDER", "public/assets")
BACKUP_FOLDER = os.getenv("TRANSALCA_BACKUP_FOLDER", "respaldos")
MAIL_SERVER = os.getenv("TRANSALCA_MAIL_SERVER", "mail.spacemail.com")
MAIL_PORT = _env_int("TRANSALCA_MAIL_PORT", 465)
MAIL_USERNAME = os.getenv("TRANSALCA_MAIL_USERNAME", "noreply@transalcagroup.com")
MAIL_PASSWORD = os.getenv("TRANSALCA_MAIL_PASSWORD", "Transalca123.")
MAIL_SENDER_NAME = os.getenv("TRANSALCA_MAIL_SENDER_NAME", "Transalca C.A.")
MAIL_DEFAULT_SENDER = os.getenv("TRANSALCA_MAIL_DEFAULT_SENDER", f"{MAIL_SENDER_NAME} <{MAIL_USERNAME}>")
APP_HOST = os.getenv("TRANSALCA_APP_HOST", "127.0.0.1")
APP_PORT = _env_int("TRANSALCA_APP_PORT", 5000)
APP_BASE_URL = os.getenv("APP_BASE_URL", os.getenv("TRANSALCA_BASE_URL", f"http://{APP_HOST}:{APP_PORT}")).rstrip("/")
APP_ENV = os.getenv("TRANSALCA_ENV", "local").strip().lower()
APP_DEBUG = _env_bool("TRANSALCA_DEBUG", APP_ENV == "local")
SESSION_COOKIE_SECURE = _env_bool("TRANSALCA_SESSION_COOKIE_SECURE", APP_ENV in {"prod", "production"})
SESSION_COOKIE_SAMESITE = os.getenv("TRANSALCA_SESSION_COOKIE_SAMESITE", "Lax")
_LOCAL_DEV_ORIGINS = {
    "http://127.0.0.1:3000",
    "http://localhost:3000",
    "http://127.0.0.1:5000",
    "http://localhost:5000",
    "http://127.0.0.1:5173",
    "http://localhost:5173",
    "http://127.0.0.1:5500",
    "http://localhost:5500",
} if APP_ENV == "local" else set()

ALLOWED_ORIGINS = _LOCAL_DEV_ORIGINS | {
    origin.strip().rstrip("/")
    for origin in os.getenv("TRANSALCA_ALLOWED_ORIGINS", "").split(",")
    if origin.strip()
}

TURNSTILE_SITE_KEY = os.getenv("TRANSALCA_TURNSTILE_SITE_KEY", "").strip()
TURNSTILE_SECRET_KEY = os.getenv("TRANSALCA_TURNSTILE_SECRET_KEY", "").strip()
TURNSTILE_VERIFY_URL = os.getenv("TRANSALCA_TURNSTILE_VERIFY_URL", "https://challenges.cloudflare.com/turnstile/v0/siteverify")
USDT_MARKUP_PERCENT = os.getenv("TRANSALCA_USDT_MARKUP_PERCENT", "0").strip().replace(",", ".") or "0"
TURNSTILE_HOSTNAMES = tuple(
    host.strip().lower() for host in os.getenv("TRANSALCA_TURNSTILE_HOSTNAMES", "").split(",") if host.strip()
)
TURNSTILE_ENABLED =_env_bool("TRANSALCA_TURNSTILE", True) and bool(TURNSTILE_SITE_KEY and TURNSTILE_SECRET_KEY)
