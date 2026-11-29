import uuid
import pytest

from helpers.api_client import unique_letters


def _rif():
    return "J-" + str(uuid.uuid4().int % 90000000 + 10000000) + "-" + str(uuid.uuid4().int % 10)


def _crear_proveedor(admin):
    rif = _rif()
    res = admin.post(
        "/api/suppliers/",
        json={"rif": rif, "nombre": "ProvOC " + unique_letters(), "telefono": "04141234567", "email": f"{unique_letters()}@prov.test"},
    )
    assert res.status_code == 200, res.text
    return rif


def _producto_activo(db):
    with db["transalca"].cursor() as cursor:
        cursor.execute("SELECT codigo FROM productos WHERE estado = 1 LIMIT 1")
        return cursor.fetchone()["codigo"]


class TestOrdenesCompraApi:

    def test_ciclo_crear_pdf_y_marcar_comprada_incrementa_stock(self, admin, db):
        rif = _crear_proveedor(admin)
        codigo = _producto_activo(db)

        with db["transalca"].cursor() as cursor:
            cursor.execute("SELECT stock FROM stock WHERE producto_codigo = %s AND sucursal_id = 1", (codigo,))
            row = cursor.fetchone()
            stock_antes = int(row["stock"]) if row else 0

        creada = admin.post(
            "/api/purchase-orders/",
            json={
                "proveedor_rif": rif,
                "sucursal_id": 1,
                "observaciones": "Reposicion backend",
                "items": [{"producto_codigo": codigo, "cantidad": 5, "precio_unitario": "20.00"}],
            },
        )
        assert creada.status_code == 200, creada.text
        oid = creada.json()["data"]["id"]

        detalle = admin.get(f"/api/purchase-orders/{oid}")
        assert detalle.status_code == 200
        assert detalle.json()["data"]["proveedor_rif"] == rif
        assert float(detalle.json()["data"]["total"]) == 100.0

        assert any(o["id"] == oid for o in admin.get("/api/purchase-orders/").json()["data"])
        assert admin.get("/api/purchase-orders/stats").status_code == 200

        pdf = admin.get(f"/api/purchase-orders/{oid}/pdf")
        assert pdf.status_code == 200
        assert pdf.headers["Content-Type"].startswith("application/pdf")
        assert pdf.content[:4] == b"%PDF"

        comprada = admin.post(f"/api/purchase-orders/{oid}/buy")
        assert comprada.status_code == 200, comprada.text

        # Marcar dos veces devuelve 400
        assert admin.post(f"/api/purchase-orders/{oid}/buy").status_code == 400

        with db["transalca"].cursor() as cursor:
            cursor.execute("SELECT stock FROM stock WHERE producto_codigo = %s AND sucursal_id = 1", (codigo,))
            stock_despues = int(cursor.fetchone()["stock"])
        assert stock_despues == stock_antes + 5

    def test_validaciones_e_inexistente(self, admin):
        assert admin.get("/api/purchase-orders/99999999").status_code == 404
        assert admin.get("/api/purchase-orders/99999999/pdf").status_code == 404
        assert admin.post("/api/purchase-orders/99999999/buy").status_code == 400

        assert admin.post("/api/purchase-orders/", json={}).status_code == 400
        assert admin.post(
            "/api/purchase-orders/",
            json={"proveedor_rif": "J-00000000-0", "sucursal_id": 1, "items": []},
        ).status_code == 400
        assert admin.post(
            "/api/purchase-orders/",
            json={"proveedor_rif": "J-00000000-0", "sucursal_id": 1, "items": [{"producto_codigo": "X", "cantidad": 0, "precio_unitario": "-5"}]},
        ).status_code == 400

    def test_autorizacion_cliente_y_vendedor_denegados(self, cliente_compartido, vendedor):
        assert cliente_compartido.get("/api/purchase-orders/").status_code == 403
        assert vendedor.get("/api/purchase-orders/").status_code == 403
        assert cliente_compartido.post("/api/purchase-orders/", json={}).status_code == 403
