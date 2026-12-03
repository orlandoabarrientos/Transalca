import pytest

from helpers.api_client import unique_letters


def _modulo_payload(**overrides):
    suf = unique_letters(6)
    data = {
        "nombre": f"mod_{suf}",
        "titulo": f"Modulo {suf}",
        "descripcion": "Modulo creado por prueba backend",
        "ruta": f"/admin/mod_{suf}",
        "icono": "fas fa-cubes",
        "grupo": "Operaciones",
        "orden": 50,
        "en_sidebar": 1,
        "publico": 0,
    }
    data.update(overrides)
    return data


class TestModulosApi:

    def test_ciclo_de_vida_sidebar_y_permisos(self, superusuario, admin, vendedor):
        payload = _modulo_payload()
        creado = superusuario.post("/api/modulos/", json=payload)
        assert creado.status_code == 200, creado.text

        todos = superusuario.get("/api/modulos/").json()["data"]
        item = next((m for m in todos if m["nombre"] == payload["nombre"]), None)
        assert item is not None
        mid = item["id"]

        assert superusuario.get(f"/api/modulos/{mid}").status_code == 200
        assert superusuario.get("/api/modulos/permissions-list").status_code == 200

        sidebar_admin = admin.get("/api/modulos/sidebar").json()["data"]
        assert any(m["nombre"] == payload["nombre"] for m in sidebar_admin)

        sidebar_vend = vendedor.get("/api/modulos/sidebar").json()["data"]
        assert isinstance(sidebar_vend, list)
        assert all(m["nombre"] != payload["nombre"] for m in sidebar_vend)

        upd = superusuario.put(f"/api/modulos/{mid}", json={**payload, "titulo": "Modulo Editado"})
        assert upd.status_code == 200, upd.text
        assert superusuario.get(f"/api/modulos/{mid}").json()["data"]["titulo"] == "Modulo Editado"

        elim = superusuario.delete(f"/api/modulos/{mid}")
        assert elim.status_code == 200

    def test_check_unique_nombre_y_ruta(self, superusuario):
        payload = _modulo_payload()
        assert superusuario.post("/api/modulos/", json=payload).status_code == 200
        item = next(m for m in superusuario.get("/api/modulos/").json()["data"] if m["nombre"] == payload["nombre"])

        assert superusuario.get("/api/modulos/check-unique", params={"field": "nombre", "value": payload["nombre"]}).json()["unique"] is False
        assert superusuario.get("/api/modulos/check-unique", params={"field": "nombre", "value": payload["nombre"], "exclude": str(item["id"])}).json()["unique"] is True
        assert superusuario.get("/api/modulos/check-unique", params={"field": "ruta", "value": payload["ruta"]}).json()["unique"] is False
        assert superusuario.get("/api/modulos/check-unique", params={"field": "ruta", "value": "/admin/libre_" + unique_letters(5)}).json()["unique"] is True

    def test_inexistente_y_validaciones(self, superusuario):
        assert superusuario.get("/api/modulos/99999999").status_code == 404
        assert superusuario.delete("/api/modulos/99999999").status_code == 404

    @pytest.mark.parametrize("campo, valor", [
        ("nombre", ""),
        ("nombre", "Con Espacios!"),
        ("ruta", ""),
        ("ruta", "https://externo.example/x"),
        ("grupo", ""),
    ])
    def test_validaciones_modulo(self, superusuario, campo, valor):
        response = superusuario.post("/api/modulos/", json=_modulo_payload(**{campo: valor}))
        assert response.status_code == 400
        assert campo in response.json()["errors"]

    def test_autorizacion_cliente_y_empleado_sin_permiso(self, cliente_compartido, empleado_sin_rol):
        assert cliente_compartido.get("/api/modulos/").status_code == 403
        assert empleado_sin_rol.get("/api/modulos/").status_code == 403
        assert empleado_sin_rol.post("/api/modulos/", json=_modulo_payload()).status_code == 403

    def test_el_administrador_no_gestiona_modulos(self, admin):
        assert admin.get("/api/modulos/").status_code == 403
        assert admin.post("/api/modulos/", json=_modulo_payload()).status_code == 403
        assert all(m["nombre"] != "modulos" for m in admin.get("/api/modulos/sidebar").json()["data"])

    def test_el_superusuario_ve_todo(self, superusuario):
        nombres = [m["nombre"] for m in superusuario.get("/api/modulos/sidebar").json()["data"]]
        assert {"modulos", "usuarios", "productos", "roles", "respaldos"} <= set(nombres)
        assert superusuario.get("/api/users/").status_code == 200
        assert superusuario.get("/api/roles/").status_code == 200
