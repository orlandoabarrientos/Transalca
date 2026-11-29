import os
import pytest

from helpers.api_client import unique_cedula
from helpers.archivos import EJECUTABLE, PNG_1X1


PROFILE_DIR = os.path.join("public", "assets", "profile_pics")


def _cleanup_photo(filename):
    if filename and filename.startswith("mec_"):
        path = os.path.join(PROFILE_DIR, filename)
        if os.path.exists(path):
            try:
                os.remove(path)
            except OSError:
                pass


def _mecanico_form(**overrides):
    data = {
        "cedula": unique_cedula(),
        "nombre": "Roberto",
        "apellido": "Silva",
        "telefono": "04121234567",
        "especialidad": "Tren delantero",
    }
    data.update(overrides)
    return data


class TestMecanicosApi:

    def test_ciclo_de_vida_completo_con_foto(self, admin):
        form = _mecanico_form()
        creado = admin.post(
            "/api/mechanics/",
            data=form,
            files={"foto_perfil": ("mecanico.png", PNG_1X1, "image/png")},
        )
        assert creado.status_code == 200, creado.text
        cedula = creado.json()["cedula"]

        detalle = admin.get(f"/api/mechanics/{cedula}")
        assert detalle.status_code == 200
        mec = detalle.json()["data"]
        assert mec["nombre"] == "Roberto"
        foto = mec.get("foto_perfil")

        try:
            assert foto and foto.startswith("mec_")
            assert any(m["cedula"] == cedula for m in admin.get("/api/mechanics/").json()["data"])

            upd = admin.put(
                "/api/mechanics/update",
                data={**form, "old_cedula": cedula, "especialidad": "Frenos y Suspension"},
            )
            assert upd.status_code == 200, upd.text
            assert admin.get(f"/api/mechanics/{cedula}").json()["data"]["especialidad"] == "Frenos y Suspension"

            hist = admin.get(f"/api/mechanics/history/{cedula}")
            assert hist.status_code == 200
            assert isinstance(hist.json()["data"], list)

            elim = admin.delete("/api/mechanics/delete", json={"cedula": cedula})
            assert elim.status_code == 200
            assert elim.json()["estado"] == 0
        finally:
            _cleanup_photo(foto)

    def test_check_unique_y_subida_invalida(self, admin):
        form = _mecanico_form()
        bad_file = admin.post(
            "/api/mechanics/",
            data=form,
            files={"foto_perfil": ("payload.exe", EJECUTABLE, "application/octet-stream")},
        )
        assert bad_file.status_code == 400
        assert "foto_perfil" in bad_file.json()["errors"]

        assert admin.post("/api/mechanics/", data=form).status_code == 200
        assert admin.post("/api/mechanics/check-unique", json={"value": form["cedula"]}).json()["exists"] is True
        assert admin.post("/api/mechanics/check-unique", json={"value": form["cedula"], "exclude": form["cedula"]}).json()["exists"] is False
        assert admin.post("/api/mechanics/check-unique", json={"value": "MAL-CED"}).status_code == 400

    def test_inexistente_y_validaciones(self, admin):
        inexistente = unique_cedula()
        assert admin.get(f"/api/mechanics/{inexistente}").status_code == 404
        assert admin.delete("/api/mechanics/delete", json={"cedula": inexistente}).status_code == 404
        assert admin.delete("/api/mechanics/delete", json={}).status_code == 400

        bad = admin.post("/api/mechanics/", data=_mecanico_form(cedula="123", nombre=""))
        assert bad.status_code == 400
        assert "cedula" in bad.json()["errors"] or "nombre" in bad.json()["errors"]

    def test_autorizacion_cliente_denegada(self, cliente_compartido, anon):
        assert anon.get("/api/mechanics/").status_code == 401
        assert cliente_compartido.get("/api/mechanics/").status_code == 403
        assert cliente_compartido.post("/api/mechanics/", data=_mecanico_form()).status_code == 403
