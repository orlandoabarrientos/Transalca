import pytest

from helpers.api_client import unique_letters


class TestMarcasApi:

    def test_ciclo_de_vida_completo(self, admin):
        nombre = "Marca " + unique_letters()
        creada = admin.post("/api/brands/", json={"nombre": nombre, "descripcion": "Fabricante de prueba"})
        assert creada.status_code == 200, creada.text
        assert creada.json()["nombre"] == nombre

        detalle = admin.get(f"/api/brands/{nombre}")
        assert detalle.status_code == 200
        assert detalle.json()["data"]["nombre"] == nombre

        actualizada = admin.put(
            "/api/brands/update",
            json={"old_nombre": nombre, "nombre": nombre, "descripcion": "Descripcion modificada"},
        )
        assert actualizada.status_code == 200
        assert admin.get(f"/api/brands/{nombre}").json()["data"]["descripcion"] == "Descripcion modificada"

        assert admin.put("/api/brands/toggle", json={"nombre": nombre}).status_code == 200
        activas = [m["nombre"] for m in admin.get("/api/brands/active").json()["data"]]
        assert nombre not in activas

    def test_soft_delete_marca(self, admin):
        nombre = "MarcaDel " + unique_letters()
        assert admin.post("/api/brands/", json={"nombre": nombre, "descripcion": "Para eliminar"}).status_code == 200
        assert admin.delete("/api/brands/delete", json={"nombre": nombre}).status_code == 200
        activas = [m["nombre"] for m in admin.get("/api/brands/active").json()["data"]]
        assert nombre not in activas

    def test_check_unique_y_listados(self, admin, cliente_compartido):
        nombre = "MarcaUniq " + unique_letters()
        assert admin.post("/api/brands/", json={"nombre": nombre}).status_code == 200
        assert admin.get("/api/brands/check-unique", params={"value": nombre}).json()["unique"] is False
        assert admin.get("/api/brands/check-unique", params={"value": nombre, "exclude": nombre}).json()["unique"] is True
        assert admin.get("/api/brands/check-unique", params={"value": "Nueva " + unique_letters()}).json()["unique"] is True
        assert admin.get("/api/brands/").status_code == 200
        assert cliente_compartido.get("/api/brands/active").status_code == 200

    def test_inexistente_y_sin_nombre(self, admin):
        inexistente = "MarcaNoExiste " + unique_letters()
        assert admin.get(f"/api/brands/{inexistente}").status_code == 404
        assert admin.delete("/api/brands/delete", json={"nombre": inexistente}).status_code == 404
        assert admin.put("/api/brands/toggle", json={"nombre": inexistente}).status_code == 404
        assert admin.delete("/api/brands/delete", json={}).status_code == 400
        assert admin.put("/api/brands/toggle", json={}).status_code == 400

    @pytest.mark.parametrize("payload, campo", [
        ({"nombre": ""}, "nombre"),
        ({"nombre": "X"}, "nombre"),
        ({"nombre": "<script>x</script>"}, "nombre"),
        ({"nombre": "M" * 101}, "nombre"),
    ])
    def test_validaciones_marca(self, admin, payload, campo):
        response = admin.post("/api/brands/", json=payload)
        assert response.status_code == 400
        assert campo in response.json()["errors"]

    def test_autorizacion_cliente_y_anonimo(self, anon, cliente_compartido):
        assert anon.get("/api/brands/").status_code == 401
        assert cliente_compartido.get("/api/brands/").status_code == 403
        assert cliente_compartido.post("/api/brands/", json={"nombre": "Marca " + unique_letters()}).status_code == 403
