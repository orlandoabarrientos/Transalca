import pytest

from helpers.api_client import unique_letters


class TestRolesApi:

    def test_ciclo_de_vida_rol_y_permisos(self, admin):
        nombre = "Rol " + unique_letters()
        creado = admin.post(
            "/api/roles/",
            json={
                "nombre": nombre,
                "descripcion": "Rol creado en prueba backend",
                "permisos": [{"modulo": "productos", "leer": 1, "crear": 0, "actualizar": 0, "eliminar": 0}],
            },
        )
        assert creado.status_code == 200, creado.text
        rid = creado.json()["id"]

        detalle = admin.get(f"/api/roles/{rid}")
        assert detalle.status_code == 200
        assert detalle.json()["data"]["nombre"] == nombre
        assert isinstance(detalle.json()["data"]["permisos"], list)

        assert any(r["id"] == rid for r in admin.get("/api/roles/").json()["data"])
        assert admin.get("/api/roles/modules").status_code == 200

        upd = admin.put(f"/api/roles/{rid}", json={"nombre": nombre, "descripcion": "Descripcion editada"})
        assert upd.status_code == 200, upd.text

        save_p = admin.post(
            f"/api/roles/{rid}/permissions",
            json={"permisos": [{"modulo": "productos", "leer": 1, "crear": 1, "actualizar": 0, "eliminar": 0}]},
        )
        assert save_p.status_code == 200, save_p.text
        perms = admin.get(f"/api/roles/{rid}/permissions").json()["data"]
        assert any(p["modulo"] == "productos" and int(p["crear"]) == 1 for p in perms)

        elim = admin.delete(f"/api/roles/{rid}")
        assert elim.status_code == 200

    def test_proteccion_rol_administrador_e_inexistentes(self, admin):
        roles = admin.get("/api/roles/").json()["data"]
        admin_rol = next(r for r in roles if r["nombre"] == "Administrador")
        assert admin.delete(f"/api/roles/{admin_rol['id']}").status_code == 400

        assert admin.get("/api/roles/99999999").status_code == 404
        assert admin.delete("/api/roles/99999999").status_code == 404
        assert admin.post("/api/roles/99999999/permissions", json={"permisos": []}).status_code == 404

    def test_validaciones_creacion_y_permisos_invalidos(self, admin):
        assert admin.post("/api/roles/", json={"nombre": ""}).status_code == 400
        assert admin.post("/api/roles/", json={"nombre": "<script>x</script>"}).status_code == 400

        rid = admin.post("/api/roles/", json={"nombre": "RolVal " + unique_letters(), "descripcion": "Val"}).json()["id"]
        bad = admin.post(
            f"/api/roles/{rid}/permissions",
            json={"permisos": [{"modulo": "MODULO INVALIDO!!", "leer": 1}]},
        )
        assert bad.status_code == 400
        assert admin.post(f"/api/roles/{rid}/permissions", json={"permisos": "no-es-lista"}).status_code == 400

    def test_autorizacion_cliente_y_vendedor_denegados(self, cliente_compartido, vendedor, anon):
        assert anon.get("/api/roles/").status_code == 401
        assert cliente_compartido.get("/api/roles/").status_code == 403
        assert vendedor.post("/api/roles/", json={"nombre": "RolNo " + unique_letters()}).status_code == 403


class TestModulosReservados:

    def test_el_administrador_no_puede_darse_el_modulo_de_modulos(self, admin):
        nombre = "Rol " + unique_letters()
        rid = admin.post("/api/roles/", json={
            "nombre": nombre, "descripcion": "Intento de escalada",
            "permisos": [{"modulo": "modulos", "leer": 1, "crear": 1, "actualizar": 1, "eliminar": 1},
                         {"modulo": "productos", "leer": 1, "crear": 0, "actualizar": 0, "eliminar": 0}],
        }).json()["id"]
        assert admin.post(f"/api/roles/{rid}/permissions", json={"permisos": [
            {"modulo": "modulos", "leer": 1, "crear": 1, "actualizar": 1, "eliminar": 1}]}).status_code == 200
        perms = admin.get(f"/api/roles/{rid}/permissions").json()["data"]
        assert all(p["modulo"] != "modulos" for p in perms)
        admin.delete(f"/api/roles/{rid}")

    def test_editar_el_rol_superusuario_no_le_quita_modulos(self, admin):
        rid = next(r["id"] for r in admin.get("/api/roles/").json()["data"] if r["nombre"] == "Superusuario")
        assert admin.post(f"/api/roles/{rid}/permissions", json={"permisos": []}).status_code == 200
        perms = admin.get(f"/api/roles/{rid}/permissions").json()["data"]
        assert any(p["modulo"] == "modulos" and int(p["leer"]) == 1 for p in perms)

    def test_el_superusuario_si_administra_modulos(self, superusuario):
        assert superusuario.get("/api/modulos/").status_code == 200
