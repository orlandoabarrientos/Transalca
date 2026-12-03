import pytest
from flask import session

import routes
from app import app
from controller import modulo_controller
from controller._guards import RESERVED_MODULES, has_any_permission, has_module_permission

ADMIN = {"user_id": 1, "user_tipo": "empleado", "roles": ["Administrador"], "permisos": {}}
SUPERUSUARIO = {"user_id": 2, "user_tipo": "empleado", "roles": ["Superusuario"],
                "permisos": {"modulos": {"crear": 1, "leer": 1, "actualizar": 1, "eliminar": 1}}}
ENCARGADO = {"user_id": 4, "user_tipo": "empleado", "roles": ["Encargado"],
             "permisos": {"productos": {"crear": 1, "leer": 1, "actualizar": 1, "eliminar": 1}}}
MODULOS = [
    {"nombre": "dashboard", "publico": 1},
    {"nombre": "productos", "publico": 0},
    {"nombre": "usuarios", "publico": 0},
    {"nombre": "modulos", "publico": 0},
]


def con_sesion(datos):
    contexto = app.test_request_context("/")
    contexto.push()
    session.update(datos)
    return contexto


@pytest.fixture
def sesion():
    contextos = []

    def abrir(datos):
        contextos.append(con_sesion(datos))
    yield abrir
    for contexto in reversed(contextos):
        contexto.pop()


def test_el_modulo_de_modulos_esta_reservado():
    assert "modulos" in RESERVED_MODULES


@pytest.mark.parametrize("accion", ["leer", "crear", "actualizar", "eliminar"])
def test_el_administrador_no_entra_a_modulos(sesion, accion):
    sesion(ADMIN)
    assert has_module_permission("modulos", accion) is False
    assert has_any_permission(("modulos", accion)) is False


def test_el_administrador_conserva_todo_lo_demas(sesion):
    sesion(ADMIN)
    for modulo in ("usuarios", "roles", "productos", "respaldos", "bitacora"):
        assert has_module_permission(modulo, "eliminar") is True
    assert has_any_permission(("modulos", "leer"), ("productos", "leer")) is True


def test_el_superusuario_tiene_todo(sesion):
    sesion(SUPERUSUARIO)
    assert has_module_permission("modulos", "actualizar") is True
    for modulo in ("usuarios", "roles", "productos", "dashboard", "respaldos", "mantenimiento"):
        assert has_module_permission(modulo, "eliminar") is True


def test_un_cliente_con_permiso_de_modulos_no_es_superusuario(sesion):
    sesion({**SUPERUSUARIO, "user_tipo": "cliente"})
    assert has_module_permission("usuarios", "leer") is False


def test_permiso_de_modulos_solo_lectura_no_es_superusuario(sesion):
    sesion({**SUPERUSUARIO, "permisos": {"modulos": {"leer": 1}}})
    assert has_module_permission("usuarios", "leer") is False


def test_el_encargado_no_administra_usuarios(sesion):
    sesion(ENCARGADO)
    assert has_module_permission("productos", "eliminar") is True
    assert has_module_permission("usuarios", "leer") is False
    assert has_module_permission("modulos", "leer") is False


@pytest.mark.parametrize("datos,esperado", [
    (ADMIN, ["dashboard", "productos", "usuarios"]),
    (SUPERUSUARIO, ["dashboard", "productos", "usuarios", "modulos"]),
    (ENCARGADO, ["dashboard", "productos"]),
])
def test_menu_lateral_por_rol(sesion, monkeypatch, datos, esperado):
    monkeypatch.setattr(modulo_controller.model, "ejecutar", lambda accion, *a: [dict(m) for m in MODULOS])
    sesion(datos)
    assert [m["nombre"] for m in modulo_controller._filtered_sidebar()] == esperado


@pytest.mark.parametrize("datos,pagina,permitido", [
    (ADMIN, "modulos", False),
    (ADMIN, "users", True),
    (SUPERUSUARIO, "modulos", True),
    (SUPERUSUARIO, "users", True),
    (SUPERUSUARIO, "dashboard", True),
])
def test_paginas_del_panel(sesion, monkeypatch, datos, pagina, permitido):
    rutas = {"modulos": {"nombre": "modulos", "estado": 1, "publico": 0},
             "users": {"nombre": "usuarios", "estado": 1, "publico": 0},
             "dashboard": {"nombre": "dashboard", "estado": 1, "publico": 1}}
    monkeypatch.setattr(routes._modulo_model, "ejecutar", lambda accion, ruta: rutas[ruta.rsplit("/", 1)[-1]])
    sesion(datos)
    assert routes._can_view_admin_page(pagina) is permitido
