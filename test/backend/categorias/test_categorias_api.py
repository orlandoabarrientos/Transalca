import os
import pytest

from helpers.api_client import unique_letters
from helpers.archivos import EJECUTABLE, PNG_1X1


UPLOAD_DIR = os.path.join("public", "assets", "images")


def _cleanup_image(filename):
    if filename and filename.startswith("cat_"):
        path = os.path.join(UPLOAD_DIR, filename)
        if os.path.exists(path):
            try:
                os.remove(path)
            except OSError:
                pass


class TestCategoriasApi:

    def test_ciclo_de_vida_completo(self, admin):
        nombre = "Cat " + unique_letters()
        creada = admin.post("/api/categories/", json={"nombre": nombre, "descripcion": "Categoria backend"})
        assert creada.status_code == 200, creada.text
        assert creada.json()["nombre"] == nombre

        detalle = admin.get(f"/api/categories/{nombre}")
        assert detalle.status_code == 200
        assert detalle.json()["data"]["nombre"] == nombre

        actualizada = admin.put(
            "/api/categories/update",
            json={"old_nombre": nombre, "nombre": nombre, "descripcion": "Descripcion actualizada"},
        )
        assert actualizada.status_code == 200
        assert admin.get(f"/api/categories/{nombre}").json()["data"]["descripcion"] == "Descripcion actualizada"

        assert admin.put("/api/categories/toggle", json={"nombre": nombre}).status_code == 200
        activas = [c["nombre"] for c in admin.get("/api/categories/active").json()["data"]]
        assert nombre not in activas

    def test_categorias_activas_son_publicas(self, anon):
        response = anon.get("/api/categories/active")
        assert response.status_code == 200
        assert isinstance(response.json()["data"], list)

    def test_check_unique_detecta_duplicado_y_libre(self, admin):
        nombre = "Cat " + unique_letters()
        assert admin.post("/api/categories/", json={"nombre": nombre, "descripcion": "Unica"}).status_code == 200
        assert admin.get("/api/categories/check-unique", params={"value": nombre}).json()["unique"] is False
        assert admin.get("/api/categories/check-unique", params={"value": nombre, "exclude": nombre}).json()["unique"] is True
        assert admin.get("/api/categories/check-unique", params={"value": "Libre " + unique_letters()}).json()["unique"] is True

    def test_subida_de_imagen_valida_y_rechazo_de_ejecutable(self, admin):
        nombre = "CatImg " + unique_letters()
        bad = admin.post(
            "/api/categories/",
            data={"nombre": nombre, "descripcion": "Con binario"},
            files={"imagen": ("virus.exe", EJECUTABLE, "application/octet-stream")},
        )
        assert bad.status_code == 400
        assert "imagen" in bad.json()["errors"]

        ok = admin.post(
            "/api/categories/",
            data={"nombre": nombre, "descripcion": "Con imagen PNG"},
            files={"imagen": ("icono.png", PNG_1X1, "image/png")},
        )
        assert ok.status_code == 200, ok.text
        imagen = admin.get(f"/api/categories/{nombre}").json()["data"].get("imagen")
        try:
            assert imagen and imagen.startswith("cat_")
        finally:
            _cleanup_image(imagen)

    def test_eliminar_y_consultar_inexistente_devuelven_404(self, admin):
        inexistente = "NoExiste " + unique_letters()
        assert admin.get(f"/api/categories/{inexistente}").status_code == 404
        assert admin.delete("/api/categories/delete", json={"nombre": inexistente}).status_code == 404
        assert admin.put("/api/categories/toggle", json={"nombre": inexistente}).status_code == 404
        assert admin.delete("/api/categories/delete", json={}).status_code == 400

    @pytest.mark.parametrize("payload, campo", [
        ({"nombre": ""}, "nombre"),
        ({"nombre": "A"}, "nombre"),
        ({"nombre": "<script>alert(1)</script>"}, "nombre"),
        ({"nombre": "C" * 101}, "nombre"),
    ])
    def test_validaciones_creacion(self, admin, payload, campo):
        response = admin.post("/api/categories/", json=payload)
        assert response.status_code == 400
        assert campo in response.json()["errors"]

    def test_cliente_no_puede_crear_ni_eliminar_categoria(self, cliente_compartido):
        assert cliente_compartido.post("/api/categories/", json={"nombre": "Cat " + unique_letters()}).status_code == 403
        assert cliente_compartido.delete("/api/categories/delete", json={"nombre": "Baterias"}).status_code == 403
