import uuid
import pytest

from helpers.api_client import unique_cedula, unique_letters, unique_suffix


def _rif():
    return "J-" + str(uuid.uuid4().int % 90000000 + 10000000) + "-" + str(uuid.uuid4().int % 10)


def _empresa_payload(**overrides):
    data = {
        "rif": _rif(),
        "razon_social": "Transporte " + unique_letters() + " CA",
        "nombre_comercial": "Trans " + unique_letters(),
        "sector": "Transporte",
        "telefono": "04141234567",
        "email": f"empresa.{unique_suffix()}@transalca.test",
        "direccion": "Zona Industrial Barquisimeto",
        "limite_credito": "1500.00",
        "dias_credito": 30,
    }
    data.update(overrides)
    return data


class TestEmpresasApi:

    def test_ciclo_de_vida_empresa_y_representantes(self, admin):
        payload = _empresa_payload()
        creada = admin.post("/api/companies/", json=payload)
        assert creada.status_code == 201, creada.text
        rif = creada.json()["id"]

        detalle = admin.get(f"/api/companies/{rif}")
        assert detalle.status_code == 200
        emp = detalle.json()["data"]
        assert emp["rif"] == rif
        assert "flota" in emp and "representantes" in emp and "ordenes" in emp

        actualizada = admin.put(
            f"/api/companies/{rif}",
            json={**payload, "sector": "Logistica", "dias_credito": 45},
        )
        assert actualizada.status_code == 200, actualizada.text

        rep_cedula = unique_cedula()
        rep = admin.post(
            f"/api/companies/{rif}/representatives",
            json={
                "cedula": rep_cedula,
                "nombre": "Luis",
                "apellido": "Mendez",
                "cargo": "Encargado de flota",
                "telefono": "04141112233",
                "email": f"rep.{unique_suffix()}@transalca.test",
            },
        )
        assert rep.status_code == 200, rep.text

        emp_con_rep = admin.get(f"/api/companies/{rif}").json()["data"]
        assert len(emp_con_rep["representantes"]) >= 1
        rid = emp_con_rep["representantes"][0]["id"]
        assert admin.put(f"/api/companies/representatives/{rid}/toggle", json={"estado": 0}).status_code == 200

        assert admin.put(f"/api/companies/{rif}/toggle").status_code == 200

    def test_listado_estadisticas_y_check_unique(self, admin):
        payload = _empresa_payload()
        assert admin.post("/api/companies/", json=payload).status_code == 201
        rif = payload["rif"]

        assert any(e["rif"] == rif for e in admin.get("/api/companies/", params={"q": rif}).json()["data"])
        assert admin.get("/api/companies/stats").status_code == 200

        assert admin.post("/api/companies/check-unique", json={"field": "rif", "value": rif}).json()["exists"] is True
        assert admin.post("/api/companies/check-unique", json={"field": "rif", "value": rif, "exclude": rif}).json()["exists"] is False
        assert admin.post("/api/companies/check-unique", json={"field": "email", "value": payload["email"]}).json()["exists"] is True
        assert admin.post("/api/companies/check-unique", json={"field": "campo_malo", "value": "x"}).status_code == 400
        assert admin.post("/api/companies/check-unique", json={"field": "rif", "value": "MALO"}).status_code == 400

    def test_empresa_inexistente_devuelve_404(self, admin):
        rif = _rif()
        assert admin.get(f"/api/companies/{rif}").status_code == 404
        assert admin.put(f"/api/companies/{rif}/toggle").status_code == 404

    @pytest.mark.parametrize("campo, valor", [
        ("rif", ""),
        ("rif", "X-1234-5"),
        ("razon_social", ""),
        ("email", "invalido"),
        ("limite_credito", "-50"),
        ("dias_credito", "-1"),
    ])
    def test_validaciones_empresa(self, admin, campo, valor):
        response = admin.post("/api/companies/", json=_empresa_payload(**{campo: valor}))
        assert response.status_code == 400
        assert campo in response.json()["errors"]

    def test_cliente_no_accede_a_gestion_de_empresas(self, cliente_compartido):
        assert cliente_compartido.get("/api/companies/").status_code == 403
        assert cliente_compartido.get("/api/companies/stats").status_code == 403
        assert cliente_compartido.post("/api/companies/", json=_empresa_payload()).status_code == 403
