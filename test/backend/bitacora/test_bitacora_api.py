from datetime import date, timedelta
import pytest


class TestBitacoraApi:

    def test_listado_paginado_y_limite_acotado(self, admin):
        res = admin.get("/api/bitacora/", params={"page": 1, "limit": 10})
        assert res.status_code == 200
        body = res.json()
        assert body["page"] == 1
        assert body["limit"] == 10
        assert isinstance(body["data"], list)
        assert isinstance(body["total"], int)

        # Limite superior acotado a MAX_PAGE_SIZE = 100
        res_max = admin.get("/api/bitacora/", params={"page": 1, "limit": 9999})
        assert res_max.status_code == 200
        assert res_max.json()["limit"] == 100

    @pytest.mark.parametrize("params", [
        {"page": "0", "limit": "10"},
        {"page": "-1", "limit": "10"},
        {"page": "1", "limit": "0"},
        {"page": "abc", "limit": "10"},
        {"page": "1", "limit": "xyz"},
    ])
    def test_paginacion_invalida_devuelve_400(self, admin, params):
        assert admin.get("/api/bitacora/", params=params).status_code == 400

    def test_filtros_por_usuario_modulo_busqueda_y_fechas(self, admin):
        me = admin.get("/auth/session").json()["user"]
        assert admin.get(f"/api/bitacora/user/{me['id']}", params={"limit": 5}).status_code == 200
        assert admin.get("/api/bitacora/module/AUTH", params={"limit": 5}).status_code == 200
        assert admin.get("/api/bitacora/search", params={"q": "login"}).status_code == 200

        hoy = date.today()
        rango = admin.get(
            "/api/bitacora/filter",
            params={"start": (hoy - timedelta(days=7)).isoformat(), "end": hoy.isoformat()},
        )
        assert rango.status_code == 200
        assert isinstance(rango.json()["data"], list)

        assert admin.get("/api/bitacora/filter").status_code == 400
        assert admin.get("/api/bitacora/filter", params={"start": hoy.isoformat()}).status_code == 400

    def test_autorizacion_cliente_y_vendedor_denegados(self, cliente_compartido, vendedor, anon):
        assert anon.get("/api/bitacora/").status_code == 401
        assert cliente_compartido.get("/api/bitacora/").status_code == 403
        assert vendedor.get("/api/bitacora/").status_code == 403
