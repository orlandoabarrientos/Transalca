import re
from model.connection import Connection
from config.validation import ValidationError, optional_text, require_text


PERMISSION_MODULE_RE = re.compile(r'^[a-z0-9_]{1,100}$')


class RoleModel(Connection):
    def __init__(self):
        super().__init__()
        self._nombre = None
        self._descripcion = None

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        if valor:
            valor = str(valor).strip()
        self._nombre = valor

    @property
    def descripcion(self):
        return self._descripcion

    @descripcion.setter
    def descripcion(self, valor):
        if valor:
            valor = str(valor).strip()
        self._descripcion = valor

    def _get_all(self):
        return self.fetch_all("mantenimiento", "SELECT * FROM roles WHERE estado = 1 ORDER BY id")

    def _get_by_id(self, role_id):
        return self.fetch_one("mantenimiento", "SELECT * FROM roles WHERE id = %s", (role_id,))

    def _validate(self, data):
        errors = {}
        nombre = require_text(errors, 'nombre', data.get('nombre'), 'El nombre', min_len=3, max_len=60, allow_serial=False)
        descripcion = optional_text(errors, 'descripcion', data.get('descripcion'), 'La descripcion', max_len=150, allow_serial=True)
        if errors:
            raise ValidationError(errors)
        return {'nombre': nombre, 'descripcion': descripcion}

    def _create(self, data):
        clean = self._validate(data)
        self.nombre = clean['nombre']
        self.descripcion = clean['descripcion']
        return self.insert("mantenimiento",
            "INSERT INTO roles (nombre, descripcion) VALUES (%s, %s)",
            (self._nombre, self._descripcion))

    def _update_role(self, role_id, data):
        clean = self._validate(data)
        self.nombre = clean['nombre']
        self.descripcion = clean['descripcion']
        return self.update("mantenimiento",
            "UPDATE roles SET nombre = %s, descripcion = %s WHERE id = %s",
            (self._nombre, self._descripcion, role_id))

    def _soft_delete(self, role_id):
        role = self._get_by_id(role_id)
        if role and role['nombre'] == 'Administrador':
            return False
        if not role:
            return None
        self.update("mantenimiento", "UPDATE roles SET estado = 0 WHERE id = %s", (role_id,))
        return 0

    def _update_status(self, role_id, estado):
        return self.update("mantenimiento",
            "UPDATE roles SET estado = %s WHERE id = %s", (estado, role_id))

    def _get_permissions(self, role_id):
        return self.fetch_all("mantenimiento",
            "SELECT * FROM permisos WHERE rol_id = %s", (role_id,))

    def _set_permission(self, role_id, modulo, crear, leer, actualizar, eliminar):
        existing = self.fetch_one("mantenimiento",
            "SELECT id FROM permisos WHERE rol_id = %s AND modulo = %s", (role_id, modulo))
        if existing:
            return self.update("mantenimiento",
                "UPDATE permisos SET crear = %s, leer = %s, actualizar = %s, eliminar = %s WHERE id = %s",
                (crear, leer, actualizar, eliminar, existing['id']))
        return self.insert("mantenimiento",
            "INSERT INTO permisos (rol_id, modulo, crear, leer, actualizar, eliminar) VALUES (%s, %s, %s, %s, %s, %s)",
            (role_id, modulo, crear, leer, actualizar, eliminar))

    @staticmethod
    def _flag(value):
        if isinstance(value, str):
            return 1 if value.strip().lower() in ('1', 'true', 'on', 'si') else 0
        return 1 if value in (1, True) else 0

    def _normalize_permissions(self, permissions):
        if permissions is None:
            return []
        if not isinstance(permissions, list):
            raise ValidationError({'permisos': 'El formato de los permisos no es valido.'})
        normalized = {}
        for perm in permissions:
            modulo = perm.get('modulo') if isinstance(perm, dict) else None
            if not isinstance(modulo, str) or not PERMISSION_MODULE_RE.fullmatch(modulo.strip()):
                raise ValidationError({'permisos': 'Hay un permiso con un modulo no valido.'})
            normalized[modulo.strip()] = {
                'modulo': modulo.strip(),
                'crear': self._flag(perm.get('crear')),
                'leer': self._flag(perm.get('leer')),
                'actualizar': self._flag(perm.get('actualizar')),
                'eliminar': self._flag(perm.get('eliminar')),
            }
        return list(normalized.values())

    def _save_all_permissions(self, role_id, permissions):
        permissions = self._normalize_permissions(permissions)
        self.delete("mantenimiento", "DELETE FROM permisos WHERE rol_id = %s", (role_id,))
        for perm in permissions:
            self.insert("mantenimiento",
                "INSERT INTO permisos (rol_id, modulo, crear, leer, actualizar, eliminar) VALUES (%s, %s, %s, %s, %s, %s)",
                (role_id, perm['modulo'], perm['crear'], perm['leer'], perm['actualizar'], perm['eliminar']))

    def _get_modules(self):
        rows = self.fetch_all("mantenimiento",
            "SELECT nombre_modulo AS modulo, titulo_modulo AS titulo, grupo_modulo AS grupo "
            "FROM modulos WHERE estado_modulo = 1 ORDER BY grupo_modulo, orden_modulo, titulo_modulo")
        return rows or []

    def ejecutar(self, accion, *args, **kwargs):
        acciones = {
            "get_all": self._get_all,
            "get_by_id": self._get_by_id,
            "create": self._create,
            "update_role": self._update_role,
            "soft_delete": self._soft_delete,
            "update_status": self._update_status,
            "get_permissions": self._get_permissions,
            "set_permission": self._set_permission,
            "save_all_permissions": self._save_all_permissions,
            "normalize_permissions": self._normalize_permissions,
            "get_modules": self._get_modules,
        }
        if accion not in acciones:
            raise ValueError("Accion no permitida")
        return acciones[accion](*args, **kwargs)
