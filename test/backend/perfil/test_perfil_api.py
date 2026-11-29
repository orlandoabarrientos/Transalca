import os
import pytest

from helpers.api_client import unique_suffix
from helpers.archivos import EJECUTABLE, PNG_1X1
from helpers.http_client import ApiClient, http_login, http_register
from helpers.test_data import TEST_PASSWORD


PROFILE_DIR = os.path.join("public", "assets", "profile_pics")


def _cleanup_profile_pic(filename):
    if filename and filename.startswith("user_"):
        path = os.path.join(PROFILE_DIR, filename)
        if os.path.exists(path):
            try:
                os.remove(path)
            except OSError:
                pass


class TestMiPerfilApi:

    def test_consultar_y_actualizar_perfil_correo_clave_y_foto(self, live_server):
        with ApiClient(live_server) as cliente:
            http_register(cliente)
            http_login(cliente, cliente.info["email"])

            perfil = cliente.get("/api/profile/")
            assert perfil.status_code == 200
            data = perfil.json()["data"]
            assert data["email"] == cliente.info["email"]
            assert "password_hash" not in data

            upd = cliente.put(
                "/api/profile/",
                json={"nombre": "Miguel", "apellido": "Perez", "telefono": "04149998877", "direccion": "Av Venezuela"},
            )
            assert upd.status_code == 200, upd.text
            assert cliente.get("/api/profile/").json()["data"]["nombre"] == "Miguel"

            nuevo_correo = f"nuevo.{unique_suffix()}@transalca.test"
            upd_email = cliente.put("/api/profile/email", json={"email": nuevo_correo})
            assert upd_email.status_code == 200, upd_email.text
            assert cliente.get("/api/profile/").json()["data"]["email"] == nuevo_correo

            # Cambio de contrasena
            nueva_clave = "NuevaClave987!"
            bad_old = cliente.put(
                "/api/profile/password",
                json={"old_password": "Incorrecta1!", "new_password": nueva_clave, "confirm_password": nueva_clave},
            )
            assert bad_old.status_code == 400

            ok_pw = cliente.put(
                "/api/profile/password",
                json={"old_password": TEST_PASSWORD, "new_password": nueva_clave, "confirm_password": nueva_clave},
            )
            assert ok_pw.status_code == 200, ok_pw.text

            # Verifica inicio de sesion con la nueva clave
            with ApiClient(live_server) as check:
                http_login(check, nuevo_correo, password=nueva_clave)

            # Foto de perfil: rechaza binario y acepta PNG
            assert cliente.post(
                "/api/profile/photo",
                files={"photo": ("mal.exe", EJECUTABLE, "application/octet-stream")},
            ).status_code == 400
            assert cliente.post("/api/profile/photo").status_code == 400

            ok_foto = cliente.post("/api/profile/photo", files={"photo": ("avatar.png", PNG_1X1, "image/png")})
            assert ok_foto.status_code == 200, ok_foto.text
            fname = ok_foto.json()["filename"]
            try:
                assert fname.startswith("user_")
            finally:
                _cleanup_profile_pic(fname)

    def test_validaciones_perfil_correo_duplicado_y_sin_sesion(self, cliente_a, cliente_b, anon):
        assert anon.get("/api/profile/").status_code == 401
        assert anon.put("/api/profile/", json={"nombre": "X"}).status_code == 401

        assert cliente_a.put("/api/profile/", json={"nombre": "", "apellido": "Perez"}).status_code == 400
        assert cliente_a.put("/api/profile/email", json={"email": "no-es-correo"}).status_code == 400
        assert cliente_a.put("/api/profile/email", json={"email": cliente_b.info["email"]}).status_code == 400
        assert cliente_a.put(
            "/api/profile/password",
            json={"old_password": TEST_PASSWORD, "new_password": "123", "confirm_password": "123"},
        ).status_code == 400
        assert cliente_a.put(
            "/api/profile/password",
            json={"old_password": TEST_PASSWORD, "new_password": "ClaveValida1!", "confirm_password": "OtraClave2!"},
        ).status_code == 400
