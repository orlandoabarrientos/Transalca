import pytest

from helpers.api_client import unique_letters, unique_suffix
from helpers.test_data import MECANICO_AJENO, TEST_USERS


def _crear_servicio_mecanico(admin, cliente_a, mec_cedula):
    srv_id = admin.post(
        "/api/services/",
        json={
            "nombre": "ServCom " + unique_letters(),
            "descripcion": "Servicio para comision",
            "precio": "80.00",
            "duracion_estimada": 45,
            "tipo": "general",
            "sucursal_ids": [1],
        },
    ).json()["id"]
    placa = "CM" + unique_suffix()[:5].upper()
    assert admin.post(
        "/api/vehicles/",
        json={"placa": placa, "marca": "Ford", "modelo": "EcoSport", "anio": 2019, "color": "Negro", "cliente_cedula": cliente_a.info["cedula"]},
    ).status_code == 201
    res = admin.post(
        "/api/service-mechanics/",
        json={
            "servicio_id": srv_id,
            "cliente_cedula": cliente_a.info["cedula"],
            "vehiculo_placa": placa,
            "mecanico_cedula": mec_cedula,
        },
    )
    assert res.status_code == 200, res.text
    return res.json()["id"]


class TestComisionesApi:

    def test_crear_comision_manual_auto_porcentaje_y_resumen(self, admin, cliente_a):
        mec_ced = TEST_USERS["mecanico"]["cedula"]
        sm_id = _crear_servicio_mecanico(admin, cliente_a, mec_ced)

        creada = admin.post(
            "/api/commissions/",
            json={"servicio_mecanico_id": sm_id, "precio_servicio": "100.00", "porcentaje_comision": 20},
        )
        assert creada.status_code == 201, creada.text
        cid = creada.json()["id"]

        detalle = admin.get(f"/api/commissions/{cid}")
        assert detalle.status_code == 200
        assert float(detalle.json()["data"]["monto_comision"]) == 20.0

        upd_pct = admin.put(f"/api/commissions/{sm_id}/percentage", json={"porcentaje_comision": 35})
        assert upd_pct.status_code == 200, upd_pct.text

        sm_id2 = _crear_servicio_mecanico(admin, cliente_a, mec_ced)
        auto = admin.post(f"/api/commissions/auto/{sm_id2}", json={"porcentaje_comision": 15})
        assert auto.status_code == 201, auto.text

        assert admin.get("/api/commissions/").status_code == 200
        assert admin.get(f"/api/commissions/summary/{mec_ced}").status_code == 200

    def test_aislamiento_entre_mecanicos_y_prohibicion_cambio_porcentaje(self, admin, mecanico, cliente_a):
        mec_ced = TEST_USERS["mecanico"]["cedula"]
        sm_propio = _crear_servicio_mecanico(admin, cliente_a, mec_ced)
        sm_ajeno = _crear_servicio_mecanico(admin, cliente_a, MECANICO_AJENO)

        cid_ajeno = admin.post(f"/api/commissions/auto/{sm_ajeno}", json={"porcentaje_comision": 10}).json()["id"]

        # Mecanico solo consulta sus propias comisiones y su resumen
        assert mecanico.get("/api/commissions/").status_code == 200
        assert mecanico.get(f"/api/commissions/summary/{mec_ced}").status_code == 200
        assert mecanico.get(f"/api/commissions/summary/{MECANICO_AJENO}").status_code == 403
        assert mecanico.get(f"/api/commissions/{cid_ajeno}").status_code == 403
        # Mecanico no puede cambiar el porcentaje de su propia comision
        assert mecanico.put(f"/api/commissions/{sm_propio}/percentage", json={"porcentaje_comision": 90}).status_code == 403

    @pytest.mark.parametrize("payload", [
        {},
        {"servicio_mecanico_id": 1, "precio_servicio": "0"},
        {"servicio_mecanico_id": 1, "precio_servicio": "-20"},
        {"servicio_mecanico_id": 1, "precio_servicio": "100", "porcentaje_comision": 0},
        {"servicio_mecanico_id": 1, "precio_servicio": "100", "porcentaje_comision": 101},
        {"servicio_mecanico_id": 99999999, "precio_servicio": "50", "porcentaje_comision": 10},
    ])
    def test_validaciones_creacion_comision(self, admin, payload):
        assert admin.post("/api/commissions/", json=payload).status_code == 400

    def test_inexistente_y_validaciones_porcentaje(self, admin, cliente_compartido):
        assert admin.get("/api/commissions/99999999").status_code == 404
        assert admin.put("/api/commissions/99999999/percentage", json={"porcentaje_comision": 0}).status_code == 400
        assert admin.put("/api/commissions/99999999/percentage", json={"porcentaje_comision": "nan"}).status_code == 400
        assert admin.post("/api/commissions/auto/99999999", json={"porcentaje_comision": 200}).status_code == 400
        assert cliente_compartido.get("/api/commissions/").status_code == 403
