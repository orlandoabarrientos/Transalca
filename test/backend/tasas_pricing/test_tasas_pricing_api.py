import pytest


class TestTasasExternasYPricingApi:

    def test_endpoints_publicos_de_tasas_bcv_y_binance(self, anon):
        general = anon.get("/api/rates/")
        assert general.status_code == 200
        data = general.json()["data"]
        assert "bcv" in data and "binance" in data

        bcv = anon.get("/api/rates/bcv")
        assert bcv.status_code == 200
        assert bcv.json()["data"]["source"] == "BCV"
        assert bcv.json()["data"]["usd"] > 0

        binance = anon.get("/api/rates/binance")
        assert binance.status_code == 200
        assert binance.json()["data"]["source"] == "Binance P2P"
        assert binance.json()["data"]["usdt_ves"] > 0

    def test_pricing_tasa_manual_scrape_calculo_y_configuracion(self, admin, cliente_compartido):
        manual = admin.post("/api/pricing/rates/manual", json={"tipo": "interna", "monto": "44.25", "fuente": "Backend Test"})
        assert manual.status_code == 200, manual.text

        scrape = admin.post("/api/pricing/rates/scrape")
        assert scrape.status_code == 200, scrape.text
        assert "bcv" in scrape.json()["data"] or "usdt" in scrape.json()["data"]

        assert cliente_compartido.get("/api/pricing/rates").status_code == 200
        activa = cliente_compartido.get("/api/pricing/rates/active")
        assert activa.status_code == 200

        calc = cliente_compartido.post("/api/pricing/calculate", json={"precio_usd": "100.00"})
        assert calc.status_code == 200, calc.text
        assert calc.json()["data"] is not None

        settings = admin.get("/api/pricing/settings")
        assert settings.status_code == 200

        upd = admin.put("/api/pricing/settings", json={"margen_seguridad_pct": "5", "banda_variacion_pct": "2"})
        assert upd.status_code == 200, upd.text

    @pytest.mark.parametrize("payload", [
        {"tipo": "interna", "monto": 0},
        {"tipo": "interna", "monto": "-5"},
        {"tipo": "interna", "monto": "nan"},
        {"tipo": "invalida", "monto": "40"},
    ])
    def test_validaciones_tasa_manual(self, admin, payload):
        assert admin.post("/api/pricing/rates/manual", json=payload).status_code == 400

    @pytest.mark.parametrize("payload", [
        {},
        {"precio_usd": 0},
        {"precio_usd": -10},
        {"precio_usd": "abc"},
    ])
    def test_validaciones_calculo_precio(self, cliente_compartido, payload):
        assert cliente_compartido.post("/api/pricing/calculate", json=payload).status_code == 400

    def test_validaciones_y_autorizacion_settings(self, admin, cliente_compartido):
        assert admin.put("/api/pricing/settings", json={}).status_code == 400
        assert admin.put("/api/pricing/settings", json={"clave_no_permitida": "1"}).status_code == 400
        assert admin.put("/api/pricing/settings", json={"margen_seguridad_pct": "150"}).status_code == 400
        assert cliente_compartido.get("/api/pricing/settings").status_code == 403
        assert cliente_compartido.put("/api/pricing/settings", json={"margen_seguridad_pct": "5"}).status_code == 403
        assert cliente_compartido.post("/api/pricing/rates/manual", json={"tipo": "interna", "monto": "40"}).status_code == 403
