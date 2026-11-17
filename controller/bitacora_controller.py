from flask import Blueprint, request, jsonify, session
from model.scoped import scoped
from model.bitacora_model import BitacoraModel

bitacora_bp = Blueprint('bitacora', __name__)
model = scoped(BitacoraModel)

MAX_PAGE_SIZE = 100


def _request_limit(default=100, maximum=100):
    try:
        limit = int(request.args.get('limit', default))
    except (TypeError, ValueError):
        limit = default
    return max(1, min(limit, maximum))


@bitacora_bp.route('/', methods=['GET'])
def get_all():
    try:
        if 'user_id' not in session:
            return jsonify({"status": "error", "message": "No autorizado"}), 401
        try:
            page = int(request.args.get('page', 1))
            limit = int(request.args.get('limit', 50))
        except (TypeError, ValueError):
            return jsonify({"status": "error", "message": "Los parametros de paginacion deben ser numericos."}), 400
        if page < 1 or limit < 1:
            return jsonify({"status": "error", "message": "Los parametros de paginacion deben ser mayores a cero."}), 400
        limit = min(limit, MAX_PAGE_SIZE)
        offset = (page - 1) * limit
        logs = model.ejecutar("get_all", limit, offset)
        total = model.ejecutar("count_all")
        return jsonify({"status": "success", "data": logs, "total": total, "page": page, "limit": limit})
    except Exception as e:
        return jsonify({"status": "error", "message": "No se pudo completar la solicitud."}), 500


@bitacora_bp.route('/user/<int:user_id>', methods=['GET'])
def get_by_user(user_id):
    try:
        if 'user_id' not in session:
            return jsonify({"status": "error", "message": "No autorizado"}), 401
        limit = _request_limit()
        return jsonify({"status": "success", "data": model.ejecutar("get_by_user", user_id, limit)})
    except Exception as e:
        return jsonify({"status": "error", "message": "No se pudo completar la solicitud."}), 500


@bitacora_bp.route('/module/<modulo>', methods=['GET'])
def get_by_module(modulo):
    try:
        if 'user_id' not in session:
            return jsonify({"status": "error", "message": "No autorizado"}), 401
        limit = _request_limit()
        return jsonify({"status": "success", "data": model.ejecutar("get_by_module", modulo, limit)})
    except Exception as e:
        return jsonify({"status": "error", "message": "No se pudo completar la solicitud."}), 500


@bitacora_bp.route('/search', methods=['GET'])
def search():
    try:
        if 'user_id' not in session:
            return jsonify({"status": "error", "message": "No autorizado"}), 401
        query = request.args.get('q', '')[:100]
        return jsonify({"status": "success", "data": model.ejecutar("search", query)})
    except Exception as e:
        return jsonify({"status": "error", "message": "No se pudo completar la solicitud."}), 500


@bitacora_bp.route('/filter', methods=['GET'])
def filter_by_date():
    try:
        if 'user_id' not in session:
            return jsonify({"status": "error", "message": "No autorizado"}), 401
        start = request.args.get('start', '')
        end = request.args.get('end', '')
        if start and end:
            return jsonify({"status": "success", "data": model.ejecutar("get_by_date_range", start, end)})
        return jsonify({"status": "error", "message": "Fechas requeridas"}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": "No se pudo completar la solicitud."}), 500
