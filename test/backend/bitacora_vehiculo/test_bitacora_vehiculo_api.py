import pytest

from helpers.api_client import unique_suffix


def _crear_vehiculo(cliente):
    placa = "BL" + unique_suffix()[:5].upper()
    res = cliente.post(
        "/api/vehicles/",
        json={
            "placa": placa,
            "marca": "Nissan",
            "modelo": "Sentra",
            "anio": 2020,
            "color": "Rojo",
            "kilometraje_actual": 40000,
            "cliente_cedula": cliente.info["cedula"],
        },
    )
    assert res.status_code == 201, res.text
    return placa


class TestBitacoraVehiculoApi:

    def test_ciclo_registro_consultas_aceite_y_aislamiento(self, admin, cliente_a, cliente_b):
        ced_a = cliente_a.info["cedula"]
        placa = _crear_vehiculo(cliente_a)

        creado = cliente_a.post(
            "/api/vehicle-log/",
            json={
                "vehiculo_id": placa,
                "cliente_cedula": ced_a,
                "tipo_evento": "cambio_aceite",
                "descripcion": "Cambio de aceite sintetico 5W30",
                "kilometraje": 45000,
            },
        )
        assert creado.status_code == 201, creado.text
        lid = creado.json()["id"]

        assert cliente_a.get(f"/api/vehicle-log/{lid}").status_code == 200
        assert cliente_a.get(f"/api/vehicle-log/vehicle/{placa}").status_code == 200
        assert cliente_a.get(f"/api/vehicle-log/client/{ced_a}").status_code == 200
        assert cliente_a.get(f"/api/vehicle-log/predictions/client/{ced_a}").status_code == 200

        oil = cliente_a.get(f"/api/vehicle-log/oil-changes/{placa}")
        assert oil.status_code == 200
        assert "count" in oil.json()["data"]

        # Aislamiento entre clientes
        assert cliente_b.get(f"/api/vehicle-log/{lid}").status_code == 403
        assert cliente_b.get(f"/api/vehicle-log/vehicle/{placa}").status_code == 403
        assert cliente_b.get(f"/api/vehicle-log/client/{ced_a}").status_code == 403
        assert cliente_b.get(f"/api/vehicle-log/predictions/client/{ced_a}").status_code == 403

        # Endpoints administrativos
        assert admin.get("/api/vehicle-log/admin", params={"vehiculo": placa}).status_code == 200
        assert admin.get("/api/vehicle-log/predictions").status_code == 200

        ciclo = admin.post("/api/vehicle-log/run-cycle")
        assert ciclo.status_code == 200, ciclo.text

        preds = admin.get("/api/vehicle-log/predictions").json()["data"]
        if preds:
            pid = preds[0]["id"]
            assert admin.put(f"/api/vehicle-log/predictions/{pid}/attend").status_code == 200

    @pytest.mark.parametrize("km", [-1, "abc", "12.5", 10000000, True])
    def test_kilometraje_invalido_devuelve_400(self, cliente_a, km):
        placa = _crear_vehiculo(cliente_a)
        res = cliente_a.post(
            "/api/vehicle-log/",
            json={"vehiculo_id": placa, "cliente_cedula": cliente_a.info["cedula"], "kilometraje": km},
        )
        assert res.status_code == 400

    def test_validaciones_inexistente_y_autorizacion(self, admin, cliente_a, anon):
        assert anon.get("/api/vehicle-log/admin").status_code == 401
        assert cliente_a.get("/api/vehicle-log/admin").status_code == 403
        assert cliente_a.get("/api/vehicle-log/predictions").status_code == 403
        assert cliente_a.post("/api/vehicle-log/run-cycle").status_code == 403
        assert admin.get("/api/vehicle-log/99999999").status_code == 404
        assert cliente_a.post("/api/vehicle-log/", json={}).status_code == 400
