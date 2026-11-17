import pytest

from app import PUBLIC_API_PREFIXES, app as flask_app
from controller._access import ACCESS, LOGIN, PUBLIC, STAFF, authorize, rule_for

ACCIONES = {"crear", "leer", "actualizar", "eliminar"}


def _api_endpoints():
    return sorted({rule.endpoint for rule in flask_app.url_map.iter_rules() if rule.rule.startswith("/api/")})


def _is_public_path(path):
    return any(path == p or path.startswith(p + "/") for p in PUBLIC_API_PREFIXES)


def _sesion(client, **datos):
    with client.session_transaction() as sess:
        sess.clear()
        sess.update(datos)
    return client


class TestCoberturaDeLaPolitica:

    @pytest.mark.parametrize("endpoint", _api_endpoints())
    def test_cada_endpoint_de_la_api_tiene_una_regla_explicita(self, endpoint):
        assert endpoint in ACCESS

    def test_no_hay_reglas_para_endpoints_inexistentes(self):
        assert set(ACCESS) - set(_api_endpoints()) == set()

    @pytest.mark.parametrize("endpoint, regla", sorted(ACCESS.items(), key=lambda item: item[0]))
    def test_las_reglas_tienen_un_formato_valido(self, endpoint, regla):
        if regla in (PUBLIC, LOGIN, STAFF):
            return
        assert isinstance(regla, tuple) and regla
        for modulo, accion in regla:
            assert isinstance(modulo, str) and modulo
            assert accion in ACCIONES

    def test_las_rutas_publicas_no_exigen_permisos_de_modulo(self):
        for rule in flask_app.url_map.iter_rules():
            if rule.rule.startswith("/api/") and "<" not in rule.rule and _is_public_path(rule.rule.rstrip("/")):
                assert rule_for(rule.endpoint) in (PUBLIC, LOGIN), rule.rule

    def test_un_endpoint_desconocido_solo_exige_sesion(self):
        assert rule_for("no.existe") == LOGIN


class TestAutorizacion:

    @pytest.fixture
    def contexto(self):
        with flask_app.test_request_context("/api/users/"):
            yield

    def _con(self, **datos):
        from flask import session
        session.clear()
        session.update(datos)

    def test_el_cliente_no_pasa_una_regla_de_modulo(self, contexto):
        self._con(user_id=5, user_tipo="cliente", roles=["Cliente"], permisos={"usuarios": {"leer": 1}})
        respuesta, estado = authorize("users.get_all")
        assert estado == 403

    def test_el_empleado_sin_permiso_no_pasa(self, contexto):
        self._con(user_id=5, user_tipo="empleado", roles=[], permisos={})
        assert authorize("users.get_all")[1] == 403

    def test_el_empleado_con_el_permiso_pasa(self, contexto):
        self._con(user_id=5, user_tipo="empleado", roles=["Soporte"], permisos={"usuarios": {"leer": 1}})
        assert authorize("users.get_all") is None

    def test_leer_no_concede_escribir(self, contexto):
        self._con(user_id=5, user_tipo="empleado", roles=["Soporte"], permisos={"usuarios": {"leer": 1, "crear": 0}})
        assert authorize("users.create")[1] == 403

    def test_basta_uno_de_los_permisos_alternativos(self, contexto):
        self._con(user_id=5, user_tipo="vendedor", roles=["Vendedor"], permisos={"creditos": {"leer": 1}})
        assert authorize("companies.get_all") is None

    def test_el_administrador_pasa_siempre(self, contexto):
        self._con(user_id=1, user_tipo="empleado", roles=["Administrador"], permisos={})
        assert authorize("users.delete") is None
        assert authorize("backup.restore_backup") is None

    def test_una_regla_solo_para_empleados_rechaza_al_cliente(self, contexto):
        self._con(user_id=5, user_tipo="cliente", roles=["Cliente"], permisos={})
        assert authorize("brands.get_all")[1] == 403
        self._con(user_id=6, user_tipo="mecanico", roles=["Mecanico"], permisos={})
        assert authorize("brands.get_all") is None

    def test_las_reglas_de_sesion_no_restringen(self, contexto):
        self._con(user_id=5, user_tipo="cliente", roles=["Cliente"], permisos={})
        assert authorize("orders.get_cart") is None
        assert authorize(None) is None


class TestAplicacionEnLaApi:

    @pytest.mark.parametrize("method, path", [
        ("GET", "/api/users/"), ("POST", "/api/users/"), ("POST", "/api/roles/"), ("GET", "/api/bitacora/"),
        ("GET", "/api/payments/"), ("POST", "/api/payments/1/approve"), ("POST", "/api/products/"),
        ("PUT", "/api/inventory/update-stock"), ("POST", "/api/qr/"), ("DELETE", "/api/qr/1"),
        ("GET", "/api/backup/download/x.sql"), ("DELETE", "/api/backup/delete/x.sql"),
        ("GET", "/api/service-mechanics/"), ("POST", "/api/service-mechanics/"), ("GET", "/api/reports/dashboard"),
    ])
    def test_el_cliente_recibe_403_antes_de_llegar_al_modelo(self, client, method, path):
        _sesion(client, user_id=9, user_cedula="V-9", user_tipo="cliente", roles=["Cliente"], permisos={})
        assert client.open(path, method=method, json={}).status_code == 403

    @pytest.mark.parametrize("method, path", [
        ("POST", "/api/users/"), ("POST", "/api/brands/"), ("POST", "/api/purchase-orders/"),
        ("PUT", "/api/commissions/1/percentage"), ("POST", "/api/backup/restore"), ("POST", "/api/modulos/"),
    ])
    def test_el_empleado_sin_permisos_recibe_403(self, client, method, path):
        _sesion(client, user_id=8, user_cedula="V-8", user_tipo="empleado", roles=[], permisos={})
        assert client.open(path, method=method, json={}).status_code == 403

    def test_sin_sesion_se_responde_401_y_no_403(self, client):
        assert client.get("/api/users/").status_code == 401
