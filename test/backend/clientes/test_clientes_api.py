import pytest

from helpers.api_client import unique_cedula, unique_letters, unique_suffix


def _cliente_payload(**overrides):
    data = {
        "nombre": "Carlos",
        "apellido": "Ramos",
        "cedula": unique_cedula(),
        "email": f"cliente.{unique_suffix()}@transalca.test",
        "telefono": "04141234567",
        "direccion": "Av Lara Barquisimeto",
    }
    data.update(overrides)
    return data


def _placa():
    return "AB" + unique_suffix()[:5].upper()


class TestClientesApi:

    def test_ciclo_de_vida_y_estadisticas(self, admin):
        data = _cliente_payload()
        creado = admin.post("/api/clients/", json=data)
        assert creado.status_code == 201, creado.text
        cedula = creado.json()["id"]

        detalle = admin.get(f"/api/clients/{cedula}")
        assert detalle.status_code == 200
        c = detalle.json()["data"]
        assert c["nombre"] == "Carlos"
        assert "vehiculos" in c and "ordenes" in c and "tickets" in c

        actualizado = admin.put(
            f"/api/clients/{cedula}",
            json={**data, "nombre": "Carlos Eduardo", "telefono": "04247654321"},
        )
        assert actualizado.status_code == 200, actualizado.text
        assert admin.get(f"/api/clients/{cedula}").json()["data"]["nombre"] == "Carlos Eduardo"

        stats = admin.get("/api/clients/stats")
        assert stats.status_code == 200
        assert isinstance(stats.json()["data"], dict)

        listado = admin.get("/api/clients/", params={"q": cedula})
        assert listado.status_code == 200
        assert any(item["cedula"] == cedula for item in listado.json()["data"])

        toggled = admin.put(f"/api/clients/{cedula}/toggle")
        assert toggled.status_code == 200

    def test_check_unique_cedula_email_y_campo_invalido(self, admin):
        data = _cliente_payload()
        assert admin.post("/api/clients/", json=data).status_code == 201

        assert admin.post("/api/clients/check-unique", json={"field": "cedula", "value": data["cedula"]}).json()["exists"] is True
        assert admin.post("/api/clients/check-unique", json={"field": "cedula", "value": data["cedula"], "exclude": data["cedula"]}).json()["exists"] is False
        assert admin.post("/api/clients/check-unique", json={"field": "email", "value": data["email"]}).json()["exists"] is True
        assert admin.post("/api/clients/check-unique", json={"field": "otro", "value": "x"}).status_code == 400
        assert admin.post("/api/clients/check-unique", json={"field": "cedula", "value": "123"}).status_code == 400

    def test_gestion_de_vehiculos_del_cliente_y_aislamiento(self, admin, cliente_a, cliente_b):
        ced_a = cliente_a.info["cedula"]
        placa = _placa()

        creado = cliente_a.post(
            f"/api/clients/{ced_a}/vehicles",
            json={"placa": placa, "marca": "Toyota", "modelo": "Corolla", "anio": 2020, "color": "Blanco", "kilometraje_actual": 35000},
        )
        assert creado.status_code == 201, creado.text

        assert any(v["placa"] == placa for v in cliente_a.get(f"/api/clients/{ced_a}/vehicles").json()["data"])
        assert cliente_b.get(f"/api/clients/{ced_a}/vehicles").status_code == 403
        assert cliente_b.get(f"/api/clients/{ced_a}").status_code == 403
        assert cliente_b.post(f"/api/clients/{ced_a}/vehicles", json={"placa": _placa(), "marca": "Ford", "modelo": "Fiesta"}).status_code == 403

        upd = cliente_a.put(
            f"/api/clients/{ced_a}/vehicles/{placa}",
            json={"placa": placa, "marca": "Toyota", "modelo": "Corolla", "anio": 2020, "color": "Gris"},
        )
        assert upd.status_code == 200, upd.text
        assert cliente_a.delete(f"/api/clients/{ced_a}/vehicles/{placa}").status_code == 200
        assert admin.get(f"/api/clients/{ced_a}").status_code == 200

    def test_proteccion_cliente_generico_e_inexistente(self, admin):
        assert admin.get("/api/clients/V-00000000").status_code == 403
        assert admin.put("/api/clients/V-00000000", json=_cliente_payload()).status_code == 403
        assert admin.put("/api/clients/V-00000000/toggle").status_code == 403
        assert admin.get("/api/clients/V-99988877").status_code == 404

    @pytest.mark.parametrize("campo, valor", [
        ("nombre", ""),
        ("nombre", "<script>x</script>"),
        ("cedula", "INVALIDA"),
        ("email", "correo-malo"),
        ("telefono", "123"),
    ])
    def test_validaciones_creacion_cliente(self, admin, campo, valor):
        response = admin.post("/api/clients/", json=_cliente_payload(**{campo: valor}))
        assert response.status_code == 400
        assert campo in response.json()["errors"]
