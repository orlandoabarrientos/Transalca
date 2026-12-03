from flask import Blueprint, jsonify
import time
import threading
import logging

logger = logging.getLogger(__name__)
rates_bp = Blueprint('rates', __name__)


_cache = {
    "data": None,
    "timestamp": 0,
    "lock": threading.Lock()
}
CACHE_TTL = 300


def _fetch_rates():
    from model import pricing_service
    rates, _cached = pricing_service.current_rates(force=True)
    return rates


@rates_bp.route('/', methods=['GET'])
def get_rates():
    try:
        now = time.time()
        with _cache["lock"]:
            if _cache["data"] and (now - _cache["timestamp"]) < CACHE_TTL:
                return jsonify({"status": "success", "data": _cache["data"], "cached": True})
            
            rates = _fetch_rates()
            _cache["data"] = rates
            _cache["timestamp"] = now

        return jsonify({"status": "success", "data": rates, "cached": False})

    except Exception as e:
        logger.error("Error in rates endpoint: %s", e)
        return jsonify({"status": "error", "message": "No se pudieron obtener las tasas de cambio."}), 500


@rates_bp.route('/bcv', methods=['GET'])
def get_bcv_only():
    try:
        from model.bcv_rate_model import get_bcv_rates
        bcv = get_bcv_rates()
        return jsonify({
            "status": "success",
            "data": {
                "usd": round(bcv.get("usd", 0), 4),
                "eur": round(bcv.get("eur", 0), 4),
                "source": "BCV"
            }
        })
    except Exception:
        return jsonify({"status": "error", "message": "No se pudo consultar la tasa BCV."}), 502


@rates_bp.route('/binance', methods=['GET'])
def get_binance_only():
    try:
        from model.binance_rate_model import get_usdt_rate_ves
        rate = get_usdt_rate_ves()
        return jsonify({
            "status": "success",
            "data": {
                "usdt_ves": round(rate, 2),
                "source": "Binance P2P"
            }
        })
    except Exception:
        return jsonify({"status": "error", "message": "No se pudo consultar la tasa USDT."}), 502
