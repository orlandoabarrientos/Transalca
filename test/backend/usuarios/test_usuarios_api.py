import pytest

from helpers.api_client import unique_cedula, unique_suffix
from helpers.http_client import ApiClient, http_login
from helpers.test_data import TEST_PASSWORD, TEST_USERS


def _empleado(**overrides):
    data = {
        "nombre": "Andrea",
        "apellido": "Torres",
        "cedula": unique_cedula(),
        "email": f"andrea.{unique_suffix()}@transalca.test",
        "telefono": "04121234567",
        "tipo": "empleado",
        "rol_id": 2,
        "password": TEST_PASSWORD,
        "confirm_password": TEST_PASSWORD,
    }
    data.update(overrides)
    return data


class TestUsuariosApi:

    def test_ciclo_de_vida_crear_login_desactivar(self, live_server, admin):
        data = _empleado()
        creado = admin.post("/api/users/", json=data)
        assert creado.status_code == 200, creado.text
        user_id = creado.json()["id"]

        detalle = admin.get(f"/api/users/{user_id}").json()["data"]
        assert detalle["email"] == data["email"]
        assert [r["nombre"] for r in detalle["roles"]] == ["Vendedor"]

        with ApiClient(live_server) as nuevo:
            http_login(nuevo, data["email"])
            assert nuevo.get("/auth/session").json()["user"]["roles"] == ["Vendedor"]

        assert admin.put(f"/api/users/{user_id}/status", json={"estado": 0}).status_code == 200
        with ApiClient(live_server) as nuevo:
            response = nuevo.post("/auth/do_login", json={"email": data["email"], "password": TEST_PASSWORD})
            assert response.status_code == 403

    @pytest.mark.parametrize("estado", ["2", "activo", None, -1])
    def test_estado_invalido_devuelve_400(self, admin, estado):
        user_id = admin.post("/api/users/", json=_empleado()).json()["id"]
        assert admin.put(f"/api/users/{user_id}/status", json={"estado": estado}).status_code == 400

    def test_check_unique_de_correo_y_cedula(self, admin):
        data = _empleado()
        admin.post("/api/users/", json=data)
        assert admin.post("/api/users/check-unique", json={"field": "email", "value": data["email"]}).json()["exists"] is True
        assert admin.post("/api/users/check-unique", json={"field": "cedula", "value": data["cedula"]}).json()["exists"] is True
        assert admin.post("/api/users/check-unique", json={"field": "email", "value": f"libre.{unique_suffix()}@x.com"}).json()["exists"] is False
        assert admin.post("/api/users/check-unique", json={"field": "password_hash", "value": "x"}).status_code == 400

    def test_listado_es_json_con_lista(self, admin):
        response = admin.get("/api/users/")
        assert response.status_code == 200
        assert response.headers["Content-Type"].startswith("application/json")
        assert isinstance(response.json()["data"], list)

    def test_listado_no_contiene_hashes(self, admin):
        assert "password_hash" not in admin.get("/api/users/").text


class TestRolSuperusuario:

    def test_el_administrador_no_puede_crear_superusuarios(self, admin):
        rid = next(r["id"] for r in admin.get("/api/roles/").json()["data"] if r["nombre"] == "Superusuario")
        respuesta = admin.post("/api/users/", json=_empleado(rol_id=rid))
        assert respuesta.status_code == 400
        assert "superusuario" in respuesta.json()["errors"]["rol_id"].lower()

    def test_el_administrador_si_crea_encargados(self, admin):
        rid = next(r["id"] for r in admin.get("/api/roles/").json()["data"] if r["nombre"] == "Encargado")
        assert admin.post("/api/users/", json=_empleado(rol_id=rid)).status_code == 200


def _rol(cliente, nombre):
    return next(r["id"] for r in cliente.get("/api/roles/").json()["data"] if r["nombre"] == nombre)


def _id_por_correo(cliente, correo):
    return next(u["id"] for u in cliente.get("/api/users/").json()["data"] if u["email"] == correo)


class TestAdministradoresProtegidos:

    @pytest.fixture
    def otro_admin(self, admin):
        creado = admin.post("/api/users/", json=_empleado(rol_id=_rol(admin, "Administrador")))
        assert creado.status_code == 200, creado.text
        return creado.json()["id"]

    def test_un_admin_no_elimina_a_otro_admin(self, admin, otro_admin):
        respuesta = admin.delete(f"/api/users/{otro_admin}")
        assert respuesta.status_code == 403
        assert "superusuario" in respuesta.json()["message"].lower()
        assert admin.get(f"/api/users/{otro_admin}").json()["data"]["estado"] == 1

    def test_un_admin_no_desactiva_a_otro_admin(self, admin, otro_admin):
        assert admin.put(f"/api/users/{otro_admin}/status", json={"estado": 0}).status_code == 403

    def test_un_admin_no_le_quita_el_rol_a_otro_admin(self, admin, otro_admin):
        datos = admin.get(f"/api/users/{otro_admin}").json()["data"]
        cambio = {k: datos[k] for k in ("nombre", "apellido", "cedula", "email", "telefono")}
        respuesta = admin.put(f"/api/users/{otro_admin}", json={**cambio, "tipo": "empleado", "rol_id": _rol(admin, "Vendedor")})
        assert respuesta.status_code == 403

    def test_un_admin_si_edita_datos_de_otro_admin(self, admin, otro_admin):
        datos = admin.get(f"/api/users/{otro_admin}").json()["data"]
        cambio = {k: datos[k] for k in ("apellido", "cedula", "email", "telefono")}
        respuesta = admin.put(f"/api/users/{otro_admin}", json={**cambio, "nombre": "Renata", "tipo": "empleado", "rol_id": _rol(admin, "Administrador")})
        assert respuesta.status_code == 200, respuesta.text

    def test_un_admin_no_elimina_al_superusuario(self, admin):
        sid = _id_por_correo(admin, TEST_USERS["superusuario"]["email"])
        assert admin.delete(f"/api/users/{sid}").status_code == 403

    def test_un_admin_si_elimina_a_un_vendedor(self, admin):
        creado = admin.post("/api/users/", json=_empleado())
        assert admin.delete(f"/api/users/{creado.json()['id']}").status_code == 200

    def test_el_superusuario_si_elimina_a_un_admin(self, superusuario, otro_admin):
        assert superusuario.delete(f"/api/users/{otro_admin}").status_code == 200
