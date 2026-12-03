import logging
import threading
import time
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from config import config

logger = logging.getLogger(__name__)

CENT = Decimal("0.01")
FACTOR_PLACES = Decimal("0.0000000001")
RATES_TTL = 300

_cache = {"data": None, "timestamp": 0.0}
_lock = threading.Lock()


def _decimal(value):
    try:
        number = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return None
    return number if number.is_finite() and number > 0 else None


def markup_percent():
    value = _decimal(getattr(config, "USDT_MARKUP_PERCENT", 0)) or Decimal("0")
    return min(value, Decimal("99.99"))


def _stored_rate(tipo):
    try:
        from model.connection import Connection
        row = Connection().fetch_one(
            "transalca",
            "SELECT monto FROM tasas_cambio WHERE tipo_tasa_cambio = %s "
            "ORDER BY fecha_tasa_cambio DESC, id_tasa_cambio DESC LIMIT 1",
            (tipo,))
    except Exception:
        logger.warning("No se pudo leer la tasa %s guardada.", tipo, exc_info=True)
        return None
    return _decimal(row.get("monto")) if row else None


def fetch_live_rates():
    result = {"bcv": {"usd": 0, "eur": 0, "error": None}, "binance": {"usdt_ves": 0, "error": None}}
    try:
        from model.bcv_rate_model import get_bcv_rates
        bcv = get_bcv_rates()
        result["bcv"]["usd"] = round(bcv.get("usd", 0), 4)
        result["bcv"]["eur"] = round(bcv.get("eur", 0), 4)
    except Exception as exc:
        logger.error("Error BCV: %s", exc)
        result["bcv"]["error"] = "No se pudo consultar la tasa BCV."
    try:
        from model.binance_rate_model import get_usdt_rate_ves
        result["binance"]["usdt_ves"] = round(get_usdt_rate_ves(), 2)
    except Exception as exc:
        logger.error("Error Binance: %s", exc)
        result["binance"]["error"] = "No se pudo consultar la tasa USDT."
    return result


def current_rates(force=False):
    now = time.time()
    with _lock:
        if not force and _cache["data"] and now - _cache["timestamp"] < RATES_TTL:
            return _cache["data"], True
        data = fetch_live_rates()
        if not _decimal(data["bcv"]["usd"]):
            stored = _stored_rate("bcv")
            if stored:
                data["bcv"]["usd"] = float(stored)
        if not _decimal(data["binance"]["usdt_ves"]):
            stored = _stored_rate("usdt")
            if stored:
                data["binance"]["usdt_ves"] = float(stored)
        data["pricing"] = pricing_summary(data["bcv"]["usd"], data["binance"]["usdt_ves"])
        _cache["data"] = data
        _cache["timestamp"] = now
        return data, False


def clear_cache():
    with _lock:
        _cache["data"] = None
        _cache["timestamp"] = 0.0


def factor_for(usdt_rate, bcv_rate, markup=None):
    usdt = _decimal(usdt_rate)
    bcv = _decimal(bcv_rate)
    if not usdt or not bcv:
        return Decimal("1")
    margin = markup_percent() if markup is None else Decimal(str(markup))
    return (usdt * (1 + margin / 100) / bcv).quantize(FACTOR_PLACES, ROUND_HALF_UP)


def pricing_summary(bcv_rate, usdt_rate):
    adjusted = bool(_decimal(bcv_rate) and _decimal(usdt_rate))
    return {
        "adjusted": adjusted,
        "factor": f"{factor_for(usdt_rate, bcv_rate):.10f}",
        "markup_percent": f"{markup_percent():.2f}",
        "bcv": float(_decimal(bcv_rate) or 0),
        "usdt": float(_decimal(usdt_rate) or 0),
    }


class Pricing:
    def __init__(self, bcv_rate, usdt_rate):
        self.bcv = _decimal(bcv_rate)
        self.usdt = _decimal(usdt_rate)
        self.factor = factor_for(self.usdt, self.bcv)

    @property
    def adjusted(self):
        return bool(self.bcv and self.usdt)

    def store_price(self, base):
        amount = _decimal(base) or Decimal("0")
        return (amount * self.factor).quantize(CENT, ROUND_HALF_UP)

    def bolivares(self, store_price):
        if not self.bcv:
            return None
        return (Decimal(str(store_price)) * self.bcv).quantize(CENT, ROUND_HALF_UP)


def current_pricing():
    data, _cached = current_rates()
    return Pricing(data["bcv"]["usd"], data["binance"]["usdt_ves"])
