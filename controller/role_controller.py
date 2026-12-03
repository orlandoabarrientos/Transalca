from flask import Blueprint, request, jsonify, session
from model.scoped import scoped
from model.role_model import RoleModel

from config.validation import ValidationError
from controller._guards import RESERVED_MODULES, can_grant_reserved

role_bp = Blueprint('roles', __name__)
model = scoped(RoleModel)


def _protect_reserved(role_id, permisos):
    permisos = model.ejecutar("normalize_permissions", permisos)
    if can_grant_reserved():
        return permisos
    conservados = [p for p in permisos if p['modulo'] not in RESERVED_MODULES]
    if role_id:
        for actual in model.ejecutar("get_permissions", role_id) or []:
            if actual.get('modulo') in RESERVED_MODULES:
                conservados.append({k: actual.get(k) for k in ('modulo', 'crear', 'leer', 'actualizar', 'eliminar')})
    return conservados



@role_bp.route('/', methods=['GET'])
def get_all():
    try:
        if 'user_id' not in session:
            return jsonify({"status": "error", "message": "No autorizado"}), 401
        return jsonify({"status": "success", "data": model.ejecutar("get_all")})
    except Exception as e:
        return jsonify({"status": "error", "message": "No se pudo completar la solicitud."}), 500


@role_bp.route('/<int:role_id>', methods=['GET'])
def get_one(role_id):
    try:
        if 'user_id' not in session:
            return jsonify({"status": "error", "message": "No autorizado"}), 401
        role = model.ejecutar("get_by_id", role_id)
        if role:
            role['permisos'] = model.ejecutar("get_permissions", role_id)
            return jsonify({"status": "success", "data": role})
        return jsonify({"status": "error", "message": "Rol no encontrado"}), 404
    except Exception as e:
        return jsonify({"status": "error", "message": "No se pudo completar la solicitud."}), 500


@role_bp.route('/', methods=['POST'])
def create():
    try:
        if 'user_id' not in session:
            return jsonify({"status": "error", "message": "No autorizado"}), 401
        data = request.get_json() or {}
        permisos = _protect_reserved(None, data.get('permisos'))
        role_id = model.ejecutar("create", data)
        if permisos:
            model.ejecutar("save_all_permissions", role_id, permisos)
        return jsonify({"status": "success", "message": "Rol registrado correctamente", "id": role_id})
    except ValidationError as e:
        return jsonify({"status": "error", "message": e.message, "errors": e.errors}), 400
    except Exception:
        return jsonify({"status": "error", "message": "No se pudo registrar el rol"}), 500


@role_bp.route('/<int:role_id>', methods=['PUT'])
def update(role_id):
    try:
        if 'user_id' not in session:
            return jsonify({"status": "error", "message": "No autorizado"}), 401
        data = request.get_json() or {}
        permisos = _protect_reserved(role_id, data.get('permisos'))
        model.ejecutar("update_role", role_id, data)
        if permisos:
            model.ejecutar("save_all_permissions", role_id, permisos)
        return jsonify({"status": "success", "message": "Rol modificado correctamente"})
    except ValidationError as e:
        return jsonify({"status": "error", "message": e.message, "errors": e.errors}), 400
    except Exception:
        return jsonify({"status": "error", "message": "No se pudo modificar el rol"}), 500


@role_bp.route('/<int:role_id>', methods=['DELETE'])
def delete(role_id):
    try:
        if 'user_id' not in session:
            return jsonify({"status": "error", "message": "No autorizado"}), 401
        result = model.ejecutar("soft_delete", role_id)
        if result is False:
            return jsonify({"status": "error", "message": "No se puede eliminar el rol Administrador"}), 400
        if result is None:
            return jsonify({"status": "error", "message": "Rol no encontrado"}), 404


        return jsonify({"status": "success", "message": "Rol eliminado correctamente", "estado": result})
    except Exception:
        return jsonify({"status": "error", "message": "No se pudo cambiar el estado del rol"}), 500


@role_bp.route('/<int:role_id>/permissions', methods=['GET'])
def get_permissions(role_id):
    try:
        return jsonify({"status": "success", "data": model.ejecutar("get_permissions", role_id)})
    except Exception as e:
        return jsonify({"status": "error", "message": "No se pudo completar la solicitud."}), 500


@role_bp.route('/<int:role_id>/permissions', methods=['POST'])
def save_permissions(role_id):
    try:
        if 'user_id' not in session:
            return jsonify({"status": "error", "message": "No autorizado"}), 401
        data = request.get_json() or {}
        if not model.ejecutar("get_by_id", role_id):
            return jsonify({"status": "error", "message": "Rol no encontrado"}), 404
        model.ejecutar("save_all_permissions", role_id, _protect_reserved(role_id, data.get('permisos', [])))
        return jsonify({"status": "success", "message": "Permisos actualizados"})
    except ValidationError as e:
        return jsonify({"status": "error", "message": e.message, "errors": e.errors}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": "No se pudo completar la solicitud."}), 500


@role_bp.route('/modules', methods=['GET'])
def get_modules():
    try:
        return jsonify({"status": "success", "data": model.ejecutar("get_modules")})
    except Exception as e:
        return jsonify({"status": "error", "message": "No se pudo completar la solicitud."}), 500
