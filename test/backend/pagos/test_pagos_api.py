import pytest

from helpers.api_client import unique_letters
from helpers.archivos import PNG_1X1


def _crear_orden_y_comprobante(cliente, db):
    with db["transalca"].cursor() as cursor:
        cursor.execute(
            "SELECT p.codigo, s.sucursal_id, s.stock FROM productos p JOIN stock s ON s.producto_codigo = p.codigo "
            "WHERE p.estado = 1 AND s.stock > 20 ORDER BY s.stock DESC LIMIT 1"
        )
        prod = cursor.fetchone()
    assert cliente.post("/api/orders/cart/add", json={"item_id": prod["codigo"], "cantidad": 2}).status_code == 200
    checkout = cliente.post(
        "/api/orders/checkout",
        data={"metodo_pago": "transferencia", "sucursal_id": prod["sucursal_id"], "referencia": "PAG-" + unique_letters(6)},
        files={"comprobante": ("comprobante.png", PNG_1X1, "image/png")},
    )
    assert checkout.status_code == 200, checkout.text
    order_id = checkout.json()["id"]
    with db["transalca"].cursor() as cursor:
        cursor.execute("SELECT id_comprobante_pago FROM comprobantes_pago WHERE orden_venta_id = %s ORDER BY id_comprobante_pago DESC LIMIT 1", (order_id,))
        comp_id = cursor.fetchone()["id_comprobante_pago"]
    return {"order_id": order_id, "comp_id": comp_id, "codigo": prod["codigo"], "sucursal_id": prod["sucursal_id"], "stock_antes": int(prod["stock"])}


class TestPagosApi:

    def test_listar_consultar_y_aprobar_pago_descuenta_stock(self, admin, cliente_a, db):
        info = _crear_orden_y_comprobante(cliente_a, db)
        cid = info["comp_id"]

        pendientes = admin.get("/api/payments/pending")
        assert pendientes.status_code == 200
        assert any(p["id"] == cid for p in pendientes.json()["data"])

        todos = admin.get("/api/payments/", params={"estado": "pendiente"})
        assert todos.status_code == 200
        assert any(p["id"] == cid for p in todos.json()["data"])

        detalle = admin.get(f"/api/payments/{cid}")
        assert detalle.status_code == 200
        assert detalle.json()["data"]["estado"] == "pendiente"

        aprobado = admin.post(f"/api/payments/{cid}/approve")
        assert aprobado.status_code == 200, aprobado.text
        assert admin.get(f"/api/payments/{cid}").json()["data"]["estado"] == "verificado"

        with db["transalca"].cursor() as cursor:
            cursor.execute("SELECT stock FROM stock WHERE producto_codigo = %s AND sucursal_id = %s", (info["codigo"], info["sucursal_id"]))
            stock_despues = int(cursor.fetchone()["stock"])
        assert stock_despues == info["stock_antes"] - 2

    def test_rechazar_pago_y_reaprobar_reabre_orden(self, admin, cliente_a, db):
        info = _crear_orden_y_comprobante(cliente_a, db)
        cid = info["comp_id"]

        rechazado = admin.post(f"/api/payments/{cid}/reject", json={"observaciones": "Referencia ilegible"})
        assert rechazado.status_code == 200, rechazado.text
        assert admin.get(f"/api/payments/{cid}").json()["data"]["estado"] == "rechazado"

        reaprobado = admin.post(f"/api/payments/{cid}/approve")
        assert reaprobado.status_code == 200, reaprobado.text
        assert admin.get(f"/api/payments/{cid}").json()["data"]["estado"] == "verificado"

    def test_comprobante_inexistente_devuelve_404(self, admin):
        assert admin.get("/api/payments/99999999").status_code == 404
        assert admin.post("/api/payments/99999999/approve").status_code == 404
        assert admin.post("/api/payments/99999999/reject", json={"observaciones": "No existe"}).status_code == 404

    def test_autorizacion_pagos(self, cliente_compartido, mecanico, vendedor):
        assert cliente_compartido.get("/api/payments/").status_code == 403
        assert cliente_compartido.get("/api/payments/pending").status_code == 403
        assert mecanico.get("/api/payments/").status_code == 403
        assert vendedor.get("/api/payments/").status_code == 200
