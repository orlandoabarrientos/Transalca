import pytest

from helpers.api_client import unique_letters


def _metodo_payload(**overrides):
    data = {
        "nombre": "Metodo " + unique_letters(),
        "moneda": "usd",
        "permite_credito": 0,
        "datos_pago": "Cuenta USD 0001-2222-3333",
    }
    data.update(overrides)
    return data


class TestMetodosPagoApi:

    def test_ciclo_de_vida_completo(self, admin, cliente_compartido):
        payload = _metodo_payload()
        creado = admin.post("/api/payment-methods/", json=payload)
        assert creado.status_code == 201, creado.text
        mid = creado.json()["id"]

        detalle = admin.get(f"/api/payment-methods/{mid}")
        assert detalle.status_code == 200
        assert detalle.json()["data"]["nombre"] == payload["nombre"]

        assert any(m["id"] == mid for m in admin.get("/api/payment-methods/").json()["data"])
        assert any(m["id"] == mid for m in cliente_compartido.get("/api/payment-methods/active").json()["data"])

        upd = admin.put(
            f"/api/payment-methods/{mid}",
            json={**payload, "moneda": "bs", "permite_credito": 1, "datos_pago": "Pago Movil 0414-0000000"},
        )
        assert upd.status_code == 200, upd.text
        actualizado = admin.get(f"/api/payment-methods/{mid}").json()["data"]
        assert actualizado["moneda"] == "bs"

        assert admin.delete(f"/api/payment-methods/{mid}").status_code == 200
        assert mid not in [m["id"] for m in cliente_compartido.get("/api/payment-methods/active").json()["data"]]

    def test_check_unique_e_inexistente(self, admin):
        payload = _metodo_payload()
        mid = admin.post("/api/payment-methods/", json=payload).json()["id"]

        assert admin.get("/api/payment-methods/check-unique", params={"value": payload["nombre"]}).json()["unique"] is False
        assert admin.get("/api/payment-methods/check-unique", params={"value": payload["nombre"], "exclude": str(mid)}).json()["unique"] is True
        assert admin.get("/api/payment-methods/check-unique", params={"value": "Libre " + unique_letters()}).json()["unique"] is True

        assert admin.get("/api/payment-methods/99999999").status_code == 404
        assert admin.put("/api/payment-methods/99999999", json=payload).status_code == 404
        assert admin.delete("/api/payment-methods/99999999").status_code == 404

    @pytest.mark.parametrize("campo, valor", [
        ("nombre", ""),
        ("nombre", "A"),
        ("nombre", "<script>x</script>"),
        ("moneda", "bitcoin"),
        ("moneda", "euros_x"),
    ])
    def test_validaciones_metodo_pago(self, admin, campo, valor):
        response = admin.post("/api/payment-methods/", json=_metodo_payload(**{campo: valor}))
        assert response.status_code == 400
        assert campo in response.json()["errors"]

    def test_autorizacion_cliente_y_anonimo(self, anon, cliente_compartido):
        assert anon.get("/api/payment-methods/active").status_code == 401
        assert cliente_compartido.get("/api/payment-methods/").status_code == 403
        assert cliente_compartido.post("/api/payment-methods/", json=_metodo_payload()).status_code == 403
