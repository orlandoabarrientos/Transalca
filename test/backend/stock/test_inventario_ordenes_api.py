import pytest


@pytest.fixture
def producto_stock(db):
    with db["transalca"].cursor() as cursor:
        cursor.execute(
            "SELECT p.codigo, s.sucursal_id, s.stock FROM productos p JOIN stock s ON s.producto_codigo = p.codigo "
            "WHERE p.estado = 1 AND s.stock > 10 ORDER BY s.stock DESC LIMIT 1"
        )
        return cursor.fetchone()


class TestInventarioYOrdenesVentaApi:

    def test_consulta_inventario_paginado_y_por_sucursal(self, admin):
        todos = admin.get("/api/inventory/")
        assert todos.status_code == 200
        assert isinstance(todos.json()["data"], list)

        pag = admin.get("/api/inventory/", params={"page": 1, "per_page": 5, "sucursal_id": 1})
        assert pag.status_code == 200
        body = pag.json()
        assert body["page"] == 1
        assert body["per_page"] == 5
        assert len(body["data"]) <= 5

        assert admin.get("/api/inventory/", params={"sucursal_id": "abc"}).status_code == 400

    def test_bajo_stock_y_actualizacion_stock(self, admin, producto_stock):
        codigo = producto_stock["codigo"]
        sid = producto_stock["sucursal_id"]
        original = int(producto_stock["stock"])

        try:
            upd = admin.put(
                "/api/inventory/update-stock",
                json={"producto_codigo": codigo, "sucursal_id": sid, "stock": 3, "stock_minimo": 10},
            )
            assert upd.status_code == 200, upd.text

            low = admin.get("/api/inventory/low-stock")
            assert low.status_code == 200
            assert any(item["producto_codigo"] == codigo for item in low.json()["data"])
        finally:
            admin.put(
                "/api/inventory/update-stock",
                json={"producto_codigo": codigo, "sucursal_id": sid, "stock": original, "stock_minimo": 5},
            )

    @pytest.mark.parametrize("payload", [
        {"producto_codigo": "", "sucursal_id": 1, "stock": 5},
        {"producto_codigo": "NO-EXISTE-999", "sucursal_id": 1, "stock": 5},
        {"producto_codigo": "BAT-000016", "sucursal_id": 999999, "stock": 5},
        {"producto_codigo": "BAT-000016", "sucursal_id": 1, "stock": -3},
        {"producto_codigo": "BAT-000016", "sucursal_id": 1, "stock": "mucho"},
    ])
    def test_validaciones_actualizacion_stock(self, admin, payload):
        assert admin.put("/api/inventory/update-stock", json=payload).status_code == 400

    def test_reporte_ordenes_de_venta_y_detalle(self, admin, cliente_a, producto_stock):
        assert cliente_a.post("/api/orders/cart/add", json={"item_id": producto_stock["codigo"], "cantidad": 1}).status_code == 200
        checkout = cliente_a.post("/api/orders/checkout", data={"metodo_pago": "efectivo", "sucursal_id": producto_stock["sucursal_id"]})
        assert checkout.status_code == 200, checkout.text
        order_id = checkout.json()["id"]

        ordenes = admin.get("/api/inventory/sales-orders")
        assert ordenes.status_code == 200
        assert any(o.get("id") == order_id or o.get("id_orden_venta") == order_id for o in ordenes.json()["data"])

        detalle = admin.get(f"/api/inventory/sales-orders/{order_id}")
        assert detalle.status_code == 200
        assert detalle.json()["data"] is not None

        assert admin.get("/api/inventory/sales-orders/99999999").status_code == 404

    def test_autorizacion_inventario(self, cliente_compartido, anon):
        assert anon.get("/api/inventory/").status_code == 401
        assert cliente_compartido.get("/api/inventory/").status_code == 403
        assert cliente_compartido.get("/api/inventory/low-stock").status_code == 403
        assert cliente_compartido.get("/api/inventory/sales-orders").status_code == 403
        assert cliente_compartido.put("/api/inventory/update-stock", json={}).status_code == 403
