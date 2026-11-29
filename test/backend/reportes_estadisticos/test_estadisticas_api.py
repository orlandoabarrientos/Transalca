import pytest


class TestReportesEstadisticosApi:

    @pytest.mark.parametrize("path, params", [
        ("/api/stats/revenue", {"days": 30}),
        ("/api/stats/revenue", {"days": 7}),
        ("/api/stats/products", {"limit": 5}),
        ("/api/stats/status", {}),
        ("/api/stats/payments", {}),
        ("/api/stats/services", {"limit": 5}),
    ])
    def test_endpoints_estadisticos_responden_json_admin(self, admin, path, params):
        res = admin.get(path, params=params)
        assert res.status_code == 200, res.text
        assert res.headers["Content-Type"].startswith("application/json")
        body = res.json()
        assert body["status"] == "success"
        assert "data" in body

    def test_vendedor_con_permiso_reportes_accede(self, vendedor):
        assert vendedor.get("/api/stats/revenue").status_code == 200
        assert vendedor.get("/api/stats/status").status_code == 200

    @pytest.mark.parametrize("path", [
        "/api/stats/revenue",
        "/api/stats/products",
        "/api/stats/status",
        "/api/stats/payments",
        "/api/stats/services",
    ])
    def test_cliente_y_anonimo_rechazados(self, anon, cliente_compartido, mecanico, path):
        assert anon.get(path).status_code == 401
        assert cliente_compartido.get(path).status_code == 403
        assert mecanico.get(path).status_code == 403
