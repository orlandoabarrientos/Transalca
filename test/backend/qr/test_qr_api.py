import pytest

from helpers.api_client import unique_letters


class TestQrApi:

    def test_ciclo_de_vida_qr_e_imagen_png(self, admin):
        creado = admin.post(
            "/api/qr/",
            json={"tipo": "info", "contenido": "https://transalca.local/info/" + unique_letters(), "utilidad_tipo": "info"},
        )
        assert creado.status_code == 200, creado.text
        qr_id = creado.json()["id"]

        assert any(q["id"] == qr_id for q in admin.get("/api/qr/").json()["data"])

        detalle = admin.get(f"/api/qr/{qr_id}")
        assert detalle.status_code == 200
        assert detalle.json()["data"]["id"] == qr_id

        actualizado = admin.put(
            f"/api/qr/{qr_id}",
            json={"tipo": "info", "contenido": "Contenido actualizado " + unique_letters(), "utilidad_tipo": "info"},
        )
        assert actualizado.status_code == 200, actualizado.text

        escaneo = admin.get(f"/api/qr/scan/{qr_id}")
        assert escaneo.status_code == 200

        imagen = admin.get(f"/api/qr/{qr_id}/image")
        assert imagen.status_code == 200
        assert imagen.headers["Content-Type"].startswith("image/png")
        assert imagen.content[:8] == b"\x89PNG\r\n\x1a\n"

        assert admin.delete(f"/api/qr/{qr_id}").status_code == 200

    def test_qr_my_solo_para_clientes_y_aislamiento(self, admin, cliente_a, cliente_b):
        assert admin.get("/api/qr/my").status_code == 403
        mis_qrs = cliente_a.get("/api/qr/my")
        assert mis_qrs.status_code == 200
        assert isinstance(mis_qrs.json()["data"], list)

        qr_id = admin.post(
            "/api/qr/",
            json={"tipo": "info", "contenido": "QR Privado Admin " + unique_letters(), "utilidad_tipo": "info"},
        ).json()["id"]
        assert cliente_a.get(f"/api/qr/{qr_id}").status_code == 403
        assert cliente_a.get(f"/api/qr/{qr_id}/image").status_code == 403
        assert cliente_a.get(f"/api/qr/scan/{qr_id}").status_code == 403
        assert cliente_b.delete(f"/api/qr/{qr_id}").status_code == 403

    def test_qr_inexistente_y_validaciones(self, admin):
        assert admin.get("/api/qr/99999999").status_code == 404
        assert admin.get("/api/qr/99999999/image").status_code == 404
        assert admin.get("/api/qr/scan/99999999").status_code == 404
        assert admin.put("/api/qr/99999999", json={"tipo": "info", "contenido": "x"}).status_code == 404
        assert admin.delete("/api/qr/99999999").status_code == 404

        invalido = admin.post("/api/qr/", json={"tipo": "tipo_invalido", "contenido": ""})
        assert invalido.status_code == 400

    def test_cliente_no_puede_listar_ni_crear_qrs_admin(self, cliente_compartido, anon):
        assert anon.get("/api/qr/").status_code == 401
        assert cliente_compartido.get("/api/qr/").status_code == 403
        assert cliente_compartido.post("/api/qr/", json={"tipo": "info", "contenido": "prueba"}).status_code == 403
