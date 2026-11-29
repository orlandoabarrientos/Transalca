import os
import pytest

from helpers.api_client import unique_letters
from helpers.archivos import EJECUTABLE, PNG_1X1


UPLOAD_DIR = os.path.join("public", "assets", "images")


def _cleanup_promo_img(filename):
    if filename and filename.startswith("promo_"):
        path = os.path.join(UPLOAD_DIR, filename)
        if os.path.exists(path):
            try:
                os.remove(path)
            except OSError:
                pass


def _promo_payload(**overrides):
    data = {
        "nombre": "Promo " + unique_letters(),
        "descripcion": "Promocion de fidelizacion backend",
        "tipo": "puntos",
        "puntos_requeridos": 3,
        "recompensa": "Cambio de aceite gratis",
    }
    data.update(overrides)
    return data


class TestPromocionesApi:

    def test_ciclo_de_vida_promocion_e_imagen(self, admin, cliente_compartido):
        payload = _promo_payload()
        creada = admin.post("/api/promotions/", json=payload)
        assert creada.status_code == 200, creada.text
        pid = creada.json()["id"]

        assert admin.get(f"/api/promotions/{pid}").status_code == 200
        assert any(p["id"] == pid for p in admin.get("/api/promotions/").json()["data"])
        assert any(p["id"] == pid for p in cliente_compartido.get("/api/promotions/active").json()["data"])

        assert admin.get("/api/promotions/check-unique", params={"value": payload["nombre"]}).json()["unique"] is False
        assert admin.get("/api/promotions/check-unique", params={"value": payload["nombre"], "exclude": str(pid)}).json()["unique"] is True

        upd = admin.put(f"/api/promotions/{pid}", json={**payload, "puntos_requeridos": 5, "recompensa": "Alineacion gratis"})
        assert upd.status_code == 200, upd.text
        assert int(admin.get(f"/api/promotions/{pid}").json()["data"]["puntos_requeridos"]) == 5

        bad_img = admin.post(f"/api/promotions/{pid}/image", files={"image": ("mal.exe", EJECUTABLE, "application/octet-stream")})
        assert bad_img.status_code == 400

        ok_img = admin.post(f"/api/promotions/{pid}/image", files={"image": ("tarjeta.png", PNG_1X1, "image/png")})
        assert ok_img.status_code == 200, ok_img.text
        fname = ok_img.json()["filename"]
        try:
            assert fname.startswith(f"promo_{pid}_")
        finally:
            _cleanup_promo_img(fname)

        assert admin.delete(f"/api/promotions/{pid}").status_code == 200

    def test_tarjetas_fidelizacion_puntos_historial_y_aislamiento(self, admin, cliente_a, cliente_b):
        pid = admin.post("/api/promotions/", json=_promo_payload(puntos_requeridos=2)).json()["id"]
        ced_a = cliente_a.info["cedula"]

        asignada = admin.post("/api/promotions/assign-card", json={"cliente_cedula": ced_a, "promocion_id": pid})
        assert asignada.status_code == 200, asignada.text
        card_id = asignada.json()["id"]

        assert admin.get(f"/api/promotions/cards/{card_id}").status_code == 200
        assert cliente_a.get(f"/api/promotions/cards/{card_id}").status_code == 200
        assert cliente_b.get(f"/api/promotions/cards/{card_id}").status_code == 403
        assert cliente_b.get(f"/api/promotions/cards/{card_id}/history").status_code == 403
        assert cliente_b.get(f"/api/promotions/cards/client/{ced_a}").status_code == 403

        punto = admin.post(f"/api/promotions/cards/{card_id}/add-point", json={"descripcion": "Servicio alineacion"})
        assert punto.status_code == 200, punto.text

        hist = cliente_a.get(f"/api/promotions/cards/{card_id}/history")
        assert hist.status_code == 200
        assert len(hist.json()["data"]) >= 1

        assert cliente_a.get("/api/promotions/cards/my").status_code == 200
        assert admin.get("/api/promotions/cards").status_code == 200

    def test_validaciones_e_inexistentes(self, admin):
        assert admin.get("/api/promotions/99999999").status_code == 404
        assert admin.put("/api/promotions/99999999", json=_promo_payload()).status_code == 404
        assert admin.delete("/api/promotions/99999999").status_code == 404
        assert admin.get("/api/promotions/cards/99999999").status_code == 404

        assert admin.post("/api/promotions/", json=_promo_payload(nombre="")).status_code == 400
        assert admin.post("/api/promotions/", json=_promo_payload(puntos_requeridos=0)).status_code == 400
        assert admin.post("/api/promotions/assign-card", json={"cliente_cedula": "V-00000001", "promocion_id": 99999999}).status_code == 400
        assert admin.post("/api/promotions/assign-card", json={}).status_code == 400

    def test_autorizacion_cliente_no_gestiona_promociones(self, cliente_compartido):
        assert cliente_compartido.get("/api/promotions/").status_code == 403
        assert cliente_compartido.post("/api/promotions/", json=_promo_payload()).status_code == 403
        assert cliente_compartido.get("/api/promotions/cards").status_code == 403
