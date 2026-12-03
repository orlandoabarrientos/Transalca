from flask import jsonify, session

EMPLOYEE_TYPES = ('empleado', 'admin', 'vendedor', 'mecanico', 'soporte')
RESERVED_MODULES = frozenset({'modulos'})


def require_login():
    if 'user_id' not in session:
        return jsonify({"status": "error", "message": "No autorizado"}), 401
    return None


def is_employee():
    return session.get('user_tipo') in EMPLOYEE_TYPES


def is_client():
    return session.get('user_tipo') == 'cliente'


def is_own_cedula(cedula):
    return bool(cedula) and session.get('user_cedula') == cedula


def deny():
    return jsonify({"status": "error", "message": "No autorizado"}), 403


def is_admin():
    return 'Administrador' in (session.get('roles') or [])


def explicit_permission(modulo, accion='leer'):
    perms = (session.get('permisos') or {}).get(modulo) or {}
    return bool(perms.get(accion))


def can_grant_reserved():
    return all(explicit_permission(modulo, 'actualizar') for modulo in RESERVED_MODULES)


def is_superuser():
    return 'user_id' in session and is_employee() and can_grant_reserved()


def admin_covers(modulo):
    return is_superuser() or (is_admin() and modulo not in RESERVED_MODULES)


def has_module_permission(modulo, accion='leer'):
    if 'user_id' not in session:
        return False
    return admin_covers(modulo) or explicit_permission(modulo, accion)


def has_any_permission(*pairs):
    if 'user_id' not in session:
        return False
    return any(admin_covers(modulo) or explicit_permission(modulo, accion) for modulo, accion in pairs)


def staff_can(*pairs):
    return is_employee() and has_any_permission(*pairs)


def can_access_client(cedula, *pairs):
    if is_client():
        return is_own_cedula(cedula)
    if not is_employee():
        return False
    if is_own_cedula(cedula):
        return True
    if pairs:
        return has_any_permission(*pairs)
    return True


def require_module(modulo, accion='leer'):
    login = require_login()
    if login:
        return login
    if not has_module_permission(modulo, accion):
        return deny()
    return None


def json_body():
    from flask import request
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}
