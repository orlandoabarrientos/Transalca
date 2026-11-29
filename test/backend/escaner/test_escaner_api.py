import pytest

from helpers.api_client import unique_letters
from helpers.archivos import PNG_1X1


def _producto_con_stock(db):
    with db["transalca"].cursor() as cursor:
        cursor.execute(
            "SELECT p.codigo, s.sucursal_id FROM productos p JOIN stock s ON s.producto_codigo = p.codigo "
            "WHERE p.estado = 1 AND s.stock > 20 ORDER BY s.stock DESC LIMIT 1"
        )
        return cursor.fetchone()


def _crear_orden_con_comprobante(cliente, db):
    prod = _producto_con_stock(db)
    assert prod is not None
    assert cliente.post("/api/orders/cart/add", json={"item_id": prod["codigo"], "cantidad": 1}).status_code == 200
    res = cliente.post(
        "/api/orders/checkout",
        data={"metodo_pago": "transferencia", "sucursal_id": prod["sucursal_id"], "referencia": "REF-" + unique_letters(6)},
        files={"comprobante": ("pago.png", PNG_1X1, "image/png")},
    )
    assert res.status_code == 200, res.text
    return res.json()["id"]


class TestEscanerApi:

    def test_flujo_completo_solicitud_validacion_aprobacion_y_qr_factura(self, admin, cliente_a, cliente_b, db):
        orden_id = _crear_orden_con_comprobante(cliente_a, db)

        # Antes de aprobar pago, el QR de factura esta bloqueado (403)
        assert cliente_a.get(f"/api/scanner/invoice/{orden_id}/image").status_code == 403
        assert cliente_b.get(f"/api/scanner/invoice/{orden_id}/image").status_code == 403

        # Otro cliente no puede solicitar validacion de una orden ajena
        assert cliente_b.post("/api/scanner/solicitar-validacion", json={"orden_id": orden_id, "tipo": "validar_pago"}).status_code == 403

        # El dueno solicita validacion
        sol = cliente_a.post("/api/scanner/solicitar-validacion", json={"orden_id": orden_id, "tipo": "validar_pago"})
        assert sol.status_code == 200, sol.text

        # Repetir solicitud devuelve mensaje de ya pendiente sin error
        sol_dup = cliente_a.post("/api/scanner/solicitar-validacion", json={"orden_id": orden_id, "tipo": "validar_pago"})
        assert sol_dup.status_code == 200

        # Admin lista pendientes y encuentra la solicitud
        pendientes = admin.get("/api/scanner/solicitudes-pendientes")
        assert pendientes.status_code == 200
        match = next((s for s in pendientes.json()["data"] if s["orden_venta_id"] == orden_id), None)
        assert match is not None
        solicitud_id = match["id"]

        # Marcar alerta vista
        assert admin.post("/api/scanner/alerta-vista", json={"solicitud_id": solicitud_id}).status_code == 200

        # Aprobar validacion
        aprobar = admin.post("/api/scanner/responder-validacion", json={"solicitud_id": solicitud_id, "respuesta": "aprobar"})
        assert aprobar.status_code == 200, aprobar.text

        # Responder una segunda vez devuelve 400
        assert admin.post("/api/scanner/responder-validacion", json={"solicitud_id": solicitud_id, "respuesta": "aprobar"}).status_code == 400

        # Ahora el cliente propietario puede descargar el QR de factura (PNG)
        factura_qr = cliente_a.get(f"/api/scanner/invoice/{orden_id}/image")
        assert factura_qr.status_code == 200
        assert factura_qr.headers["Content-Type"].startswith("image/png")
        assert factura_qr.content[:8] == b"\x89PNG\r\n\x1a\n"

    def test_escaneo_qr_empleado_y_cliente(self, admin, cliente_a):
        qr_id = admin.post(
            "/api/qr/",
            json={"tipo": "info", "contenido": "Escaneo backend " + unique_letters(), "utilidad_tipo": "info"},
        ).json()["id"]

        scan_admin = admin.post("/api/scanner/scan", json={"raw": str(qr_id)})
        assert scan_admin.status_code == 200, scan_admin.text
        assert scan_admin.json()["data"]["qr_id"] == qr_id

        scan_cliente = cliente_a.post("/api/scanner/scan", json={"raw": f"/scanner?qr={qr_id}"})
        assert scan_cliente.status_code == 200, scan_cliente.text

        assert admin.get("/api/scanner/promotions").status_code == 200
        assert cliente_a.get("/api/scanner/promotions").status_code == 403

    def test_validaciones_y_errores_escaner(self, admin, cliente_a):
        assert admin.post("/api/scanner/scan", json={"raw": ""}).status_code == 400
        assert admin.post("/api/scanner/scan", json={"raw": "QR-INEXISTENTE-99999"}).status_code == 400
        assert cliente_a.post("/api/scanner/solicitar-validacion", json={"orden_id": "abc"}).status_code == 400
        assert cliente_a.post("/api/scanner/solicitar-validacion", json={"orden_id": 99999999, "tipo": "validar_pago"}).status_code == 404
        assert cliente_a.post("/api/scanner/solicitar-validacion", json={"orden_id": 1, "tipo": "invalido"}).status_code == 400
        assert admin.post("/api/scanner/responder-validacion", json={"solicitud_id": 99999999, "respuesta": "aprobar"}).status_code == 404
        assert admin.post("/api/scanner/responder-validacion", json={"solicitud_id": 1, "respuesta": "otra"}).status_code == 400
        assert admin.post("/api/scanner/alerta-vista", json={"solicitud_id": -1}).status_code == 400
        assert admin.get("/api/scanner/invoice/99999999/image").status_code == 404

    def test_cliente_no_accede_a_endpoints_admin_de_escaner(self, cliente_compartido, anon):
        assert anon.post("/api/scanner/scan", json={"raw": "1"}).status_code == 401
        assert cliente_compartido.get("/api/scanner/solicitudes-pendientes").status_code == 403
        assert cliente_compartido.post("/api/scanner/responder-validacion", json={"solicitud_id": 1, "respuesta": "aprobar"}).status_code == 403
        assert cliente_compartido.post("/api/scanner/alerta-vista", json={"solicitud_id": 1}).status_code == 403
