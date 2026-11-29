import os
import pytest

from helpers.api_client import unique_suffix
from helpers.archivos import EJECUTABLE, PNG_1X1


UPLOAD_DIR = os.path.join("public", "assets", "images")


def _cleanup_carnet(filename):
    if filename and filename.startswith("carnet_"):
        path = os.path.join(UPLOAD_DIR, filename)
        if os.path.exists(path):
            try:
                os.remove(path)
            except OSError:
                pass


def _placa():
    return "VH" + unique_suffix()[:5].upper()


class TestVehiculosApi:

    def test_ciclo_de_vida_km_carnet_cauchos_y_aislamiento(self, admin, cliente_a, cliente_b):
        ced_a = cliente_a.info["cedula"]
        placa = _placa()

        creado = cliente_a.post(
            "/api/vehicles/",
            json={
                "placa": placa,
                "marca": "Toyota",
                "modelo": "Hilux",
                "anio": 2021,
                "color": "Plata",
                "kilometraje_actual": 25000,
                "cliente_cedula": ced_a,
            },
        )
        assert creado.status_code == 201, creado.text

        # Aislamiento entre clientes
        assert cliente_a.get(f"/api/vehicles/{placa}").status_code == 200
        assert cliente_b.get(f"/api/vehicles/{placa}").status_code == 403
        assert cliente_b.put(f"/api/vehicles/{placa}/km", json={"kilometraje": 26000}).status_code == 403
        assert cliente_b.delete(f"/api/vehicles/{placa}").status_code == 403

        # Actualizacion de datos y kilometraje creciente vs decreciente
        assert cliente_a.put(f"/api/vehicles/{placa}", json={"placa": placa, "marca": "Toyota", "modelo": "Hilux", "anio": 2021, "color": "Negro"}).status_code == 200
        assert cliente_a.put(f"/api/vehicles/{placa}/km", json={"kilometraje": 28500}).status_code == 200
        assert cliente_a.put(f"/api/vehicles/{placa}/km", json={"kilometraje": 10000}).status_code == 400
        assert cliente_a.put(f"/api/vehicles/{placa}/km", json={"kilometraje": -5}).status_code == 400
        assert cliente_a.put(f"/api/vehicles/{placa}/km", json={"kilometraje": "abc"}).status_code == 400

        # Subida de carnet (rechaza ejecutable y acepta PNG)
        assert cliente_a.post(
            f"/api/vehicles/{placa}/carnet",
            files={"imagen": ("bad.exe", EJECUTABLE, "application/octet-stream")},
        ).status_code == 400
        up = cliente_a.post(
            f"/api/vehicles/{placa}/carnet",
            files={"imagen": ("carnet.png", PNG_1X1, "image/png")},
        )
        assert up.status_code == 200, up.text
        fname = up.json()["filename"]

        try:
            # Gestion de cauchos del vehiculo
            caucho = cliente_a.post(
                f"/api/vehicles/{placa}/cauchos",
                json={"posicion": "delantero_izq", "marca_caucho": "Michelin", "medida": "265/65R17", "km_instalacion": 28500},
            )
            assert caucho.status_code == 201, caucho.text
            cid = caucho.json()["id"]

            assert len(cliente_a.get(f"/api/vehicles/{placa}/cauchos").json()["data"]) >= 1
            assert cliente_a.put(f"/api/vehicles/cauchos/{cid}", json={"marca_caucho": "Pirelli"}).status_code == 403
            assert admin.put(f"/api/vehicles/cauchos/{cid}", json={"marca_caucho": "Pirelli", "medida": "265/65R17"}).status_code == 200
            assert admin.delete(f"/api/vehicles/cauchos/{cid}").status_code == 200

            assert admin.get("/api/vehicles/", params={"q": placa}).status_code == 200
            assert cliente_a.delete(f"/api/vehicles/{placa}").status_code == 200
        finally:
            _cleanup_carnet(fname)

    def test_validaciones_scan_title_e_inexistente(self, admin, cliente_a):
        assert admin.get("/api/vehicles/NOEXISTE99").status_code == 404
        assert cliente_a.post("/api/vehicles/", json={"placa": "", "cliente_cedula": cliente_a.info["cedula"]}).status_code == 400
        assert cliente_a.post("/api/vehicles/scan-title").status_code == 400
        assert cliente_a.post(
            "/api/vehicles/scan-title",
            files={"imagen": ("mal.exe", EJECUTABLE, "application/octet-stream")},
        ).status_code == 400
