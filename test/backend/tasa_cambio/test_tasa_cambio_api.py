from datetime import date, timedelta
import random
import pytest


def _fecha_unica():
    return (date(2030, 1, 1) + timedelta(days=random.randint(1, 1500))).isoformat()


class TestTasaCambioApi:

    def test_ciclo_de_vida_y_consultas_tasas(self, admin, cliente_compartido):
        fecha = _fecha_unica()
        creada = admin.post("/api/tasas/", json={"monto": "45.50", "fecha": fecha, "fuente": "BCV Manual"})
        assert creada.status_code == 200, creada.text
        tid = creada.json()["id"]

        assert admin.get("/api/tasas/", params={"limit": 10}).status_code == 200
        assert cliente_compartido.get("/api/tasas/latest").status_code == 200

        upd = admin.put(f"/api/tasas/{tid}", json={"monto": "46.75", "fecha": fecha, "fuente": "BCV Corregida"})
        assert upd.status_code == 200, upd.text

        elim = admin.delete(f"/api/tasas/{tid}")
        assert elim.status_code == 200

    def test_sync_scraping_y_today(self, admin):
        sync = admin.post("/api/tasas/sync-scraping")
        assert sync.status_code == 200, sync.text
        assert sync.json()["status"] == "success"

        hoy = admin.get("/api/tasas/today")
        assert hoy.status_code == 200
        assert hoy.json()["data"] is not None

    @pytest.mark.parametrize("payload", [
        {"monto": "0", "fecha": "2026-10-01"},
        {"monto": "-12.5", "fecha": "2026-10-01"},
        {"monto": "abc", "fecha": "2026-10-01"},
        {"monto": "40.00", "fecha": "fecha-invalida"},
        {"monto": "40.00", "fecha": ""},
    ])
    def test_validaciones_tasa_cambio(self, admin, payload):
        assert admin.post("/api/tasas/", json=payload).status_code == 400

    def test_autorizacion_cliente_no_modifica_tasas(self, cliente_compartido, anon):
        assert anon.get("/api/tasas/").status_code == 401
        assert cliente_compartido.post("/api/tasas/", json={"monto": "40.00", "fecha": _fecha_unica()}).status_code == 403
        assert cliente_compartido.post("/api/tasas/sync-scraping").status_code == 403
