from datetime import date, timedelta
import uuid
import pytest

from helpers.api_client import unique_letters, unique_suffix


def _rif():
    return "J-" + str(uuid.uuid4().int % 90000000 + 10000000) + "-" + str(uuid.uuid4().int % 10)


def _crear_empresa(admin):
    rif = _rif()
    res = admin.post(
        "/api/companies/",
        json={
            "rif": rif,
            "razon_social": "Credito Corp " + unique_letters() + " CA",
            "nombre_comercial": "CredCorp " + unique_letters(),
            "sector": "Transporte",
            "telefono": "04141234567",
            "email": f"cred.{unique_suffix()}@transalca.test",
            "direccion": "Barquisimeto",
            "limite_credito": "5000.00",
            "dias_credito": 30,
        },
    )
    assert res.status_code == 201, res.text
    return rif


def _crear_credito(admin, rif, total="200.00"):
    hoy = date.today()
    res = admin.post(
        "/api/credit/",
        json={
            "cliente_cedula": rif,
            "total": total,
            "fecha_inicio": hoy.isoformat(),
            "fecha_fin": (hoy + timedelta(days=30)).isoformat(),
        },
    )
    assert res.status_code == 200, res.text
    return res.json()["data"]["id"]


class TestCreditoApi:

    def test_ciclo_abono_reversion_y_liquidacion(self, admin):
        rif = _crear_empresa(admin)
        oid = _crear_credito(admin, rif, total="200.00")

        assert any(c["id"] == oid for c in admin.get("/api/credit/", params={"q": rif}).json()["data"])
        assert admin.get("/api/credit/stats").status_code == 200

        abono = admin.put(f"/api/credit/{oid}/payment", json={"monto": "75.00"})
        assert abono.status_code == 200, abono.text
        assert float(abono.json()["data"]["monto_deuda"]) == 125.0
        assert abono.json()["data"]["pagado"] is False

        pagos = admin.get(f"/api/credit/{oid}/payments")
        assert pagos.status_code == 200
        assert len(pagos.json()["data"]) == 1

        rev = admin.put(f"/api/credit/{oid}/revert")
        assert rev.status_code == 200, rev.text
        pagos_tras_rev = admin.get(f"/api/credit/{oid}/payments").json()["data"]
        assert len(pagos_tras_rev) == 1
        assert int(pagos_tras_rev[0]["revertido"]) == 1

        pagado = admin.put(f"/api/credit/{oid}/paid")
        assert pagado.status_code == 200, pagado.text

    def test_actualizar_fechas_estado_y_anular(self, admin):
        rif = _crear_empresa(admin)
        oid = _crear_credito(admin, rif, total="150.00")

        hoy = date.today()
        upd = admin.put(
            f"/api/credit/{oid}/dates",
            json={
                "fecha_inicio": hoy.isoformat(),
                "fecha_fin": (hoy + timedelta(days=45)).isoformat(),
                "total": "180.00",
            },
        )
        assert upd.status_code == 200, upd.text

        st = admin.put(f"/api/credit/{oid}/status", json={"estado": "aprobado"})
        assert st.status_code == 200, st.text

        anular = admin.put(f"/api/credit/{oid}/anular")
        assert anular.status_code == 200, anular.text

    def test_validaciones_creacion_abono_y_estado(self, admin):
        rif = _crear_empresa(admin)
        hoy = date.today()

        assert admin.post(
            "/api/credit/",
            json={"cliente_cedula": rif, "total": "-10", "fecha_inicio": hoy.isoformat(), "fecha_fin": (hoy + timedelta(days=10)).isoformat()},
        ).status_code == 400
        assert admin.post(
            "/api/credit/",
            json={"cliente_cedula": rif, "total": "100", "fecha_inicio": (hoy + timedelta(days=10)).isoformat(), "fecha_fin": hoy.isoformat()},
        ).status_code == 400

        oid = _crear_credito(admin, rif, total="100.00")
        assert admin.put(f"/api/credit/{oid}/payment", json={"monto": "0"}).status_code == 400
        assert admin.put(f"/api/credit/{oid}/payment", json={"monto": "500"}).status_code == 400
        assert admin.put(f"/api/credit/{oid}/status", json={"estado": "inventado"}).status_code == 400
        assert admin.put("/api/credit/99999999/status", json={"estado": "activo"}).status_code in (400, 404)

    def test_autorizacion_cliente_y_mecanico_denegados(self, cliente_compartido, mecanico):
        assert cliente_compartido.get("/api/credit/").status_code == 403
        assert cliente_compartido.get("/api/credit/stats").status_code == 403
        assert mecanico.get("/api/credit/").status_code == 403
