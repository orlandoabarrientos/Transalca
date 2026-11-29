import os
import pytest

from helpers.api_client import unique_letters, unique_suffix
from helpers.archivos import EJECUTABLE, PNG_1X1


UPLOAD_DIR = os.path.join("public", "assets", "product_imgs")


def _cleanup_product_img(filename):
    if filename and filename.startswith("prod_"):
        path = os.path.join(UPLOAD_DIR, filename)
        if os.path.exists(path):
            try:
                os.remove(path)
            except OSError:
                pass


@pytest.fixture
def cat_y_marca(admin):
    categoria = "CatProd " + unique_letters()
    marca = "MarProd " + unique_letters()
    assert admin.post("/api/categories/", json={"nombre": categoria, "descripcion": "Cat para prod"}).status_code == 200
    assert admin.post("/api/brands/", json={"nombre": marca, "descripcion": "Marca para prod"}).status_code == 200
    return {"categoria": categoria, "marca": marca}


def _producto_payload(cat_y_marca, **overrides):
    data = {
        "codigo": f"TST-{unique_suffix().upper()}",
        "nombre": "Repuesto " + unique_letters(),
        "descripcion": "Repuesto automotriz de prueba",
        "precio": "42.50",
        "categoria": cat_y_marca["categoria"],
        "marca": cat_y_marca["marca"],
        "sucursal_ids": [1],
    }
    data.update(overrides)
    return data


class TestProductosApi:

    def test_ciclo_de_vida_y_filtros(self, admin, cat_y_marca):
        payload = _producto_payload(cat_y_marca)
        creado = admin.post("/api/products/", json=payload)
        assert creado.status_code == 200, creado.text
        codigo = creado.json()["codigo"]

        detalle = admin.get(f"/api/products/detail/{codigo}")
        assert detalle.status_code == 200
        assert detalle.json()["data"]["nombre"] == payload["nombre"]
        assert float(detalle.json()["data"]["precio"]) == 42.5

        assert codigo in [p["codigo"] for p in admin.get(f"/api/products/category/{cat_y_marca['categoria']}").json()["data"]]
        assert codigo in [p["codigo"] for p in admin.get(f"/api/products/brand/{cat_y_marca['marca']}").json()["data"]]
        assert codigo in [p["codigo"] for p in admin.get("/api/products/sucursal/1").json()["data"]]
        assert codigo in [p["codigo"] for p in admin.get("/api/products/search", params={"q": codigo}).json()["data"]]

        actualizado = admin.put(
            "/api/products/update",
            json={**payload, "old_codigo": codigo, "precio": "55.00"},
        )
        assert actualizado.status_code == 200, actualizado.text
        assert float(admin.get(f"/api/products/detail/{codigo}").json()["data"]["precio"]) == 55.0

        assert admin.put("/api/products/toggle", json={"codigo": codigo}).status_code == 200
        inactivos = [p["codigo"] for p in admin.get("/api/products/", params={"estado": "0"}).json()["data"]]
        assert codigo in inactivos

    def test_catalogo_publico_y_paginacion(self, anon, admin):
        pub = anon.get("/api/products/active", params={"page": 1, "per_page": 5, "sort": "price_asc"})
        assert pub.status_code == 200
        body = pub.json()
        assert body["page"] == 1
        assert body["per_page"] == 5
        assert len(body["data"]) <= 5

        pag_admin = admin.get("/api/products/", params={"page": 1, "per_page": 500})
        assert pag_admin.status_code == 200
        assert pag_admin.json()["per_page"] == 100

        bad_estado = admin.get("/api/products/", params={"estado": "9"})
        assert bad_estado.status_code == 400

    def test_check_unique_y_subida_de_imagen(self, admin, cat_y_marca):
        payload = _producto_payload(cat_y_marca)
        bad_img = admin.post(
            "/api/products/",
            data={**payload, "sucursal_ids": "1"},
            files={"imagen": ("mal.exe", EJECUTABLE, "application/octet-stream")},
        )
        assert bad_img.status_code == 400
        assert "imagen" in bad_img.json()["errors"]

        ok = admin.post(
            "/api/products/",
            data={**payload, "sucursal_ids": "1"},
            files={"imagen": ("producto.png", PNG_1X1, "image/png")},
        )
        assert ok.status_code == 200, ok.text
        codigo = ok.json()["codigo"]
        img = admin.get(f"/api/products/detail/{codigo}").json()["data"].get("imagen")
        try:
            assert img and img.startswith("prod_")
            assert admin.get("/api/products/check-unique", params={"value": codigo}).json()["exists"] is True
            assert admin.get("/api/products/check-unique", params={"value": codigo, "exclude": codigo}).json()["exists"] is False
            assert admin.get("/api/products/check-unique", params={"value": ""}).status_code == 400
        finally:
            _cleanup_product_img(img)

    def test_inexistente_devuelve_404(self, admin):
        assert admin.get("/api/products/detail/NO-EXISTE-999").status_code == 404
        assert admin.put("/api/products/toggle", json={"codigo": "NO-EXISTE-999"}).status_code == 404

    @pytest.mark.parametrize("campo, valor", [
        ("codigo", ""),
        ("nombre", ""),
        ("precio", "0"),
        ("precio", "-10"),
        ("precio", "abc"),
        ("precio", "10.999"),
        ("nombre", "<script>x</script>"),
    ])
    def test_validaciones_producto(self, admin, cat_y_marca, campo, valor):
        response = admin.post("/api/products/", json=_producto_payload(cat_y_marca, **{campo: valor}))
        assert response.status_code == 400
        assert campo in response.json()["errors"]

    def test_autorizacion_cliente_no_modifica_productos(self, cliente_compartido, cat_y_marca):
        assert cliente_compartido.post("/api/products/", json=_producto_payload(cat_y_marca)).status_code == 403
        assert cliente_compartido.put("/api/products/toggle", json={"codigo": "BAT-000016"}).status_code == 403
