import os

import pytest

from helpers.api_client import unique_suffix

DB_T = os.getenv("TEST_DB_TRANSALCA", "db_transalca_test")


class TestRespaldosApi:

    def test_crear_listar_descargar_y_eliminar_respaldo(self, admin):
        creado = admin.post("/api/backup/create")
        assert creado.status_code == 200, creado.text
        archivos = creado.json()["data"]
        assert len(archivos) >= 1
        creados = [a["filename"] for a in archivos]

        try:
            listado = admin.get("/api/backup/")
            assert listado.status_code == 200
            disponibles = [b["filename"] for b in listado.json()["data"]]
            for fname in creados:
                assert fname in disponibles

            desc = admin.get(f"/api/backup/download/{creados[0]}")
            assert desc.status_code == 200
            assert desc.content.startswith(b"-- Transalca backup")
        finally:
            for fname in creados:
                elim = admin.delete(f"/api/backup/delete/{fname}")
                assert elim.status_code == 200

    def test_subir_respaldo_valido_y_rechazar_invalido(self, admin):
        assert admin.post("/api/backup/upload").status_code == 400
        assert admin.post(
            "/api/backup/upload",
            files={"backup": ("malicioso.exe", b"MZ\x90\x00", "application/octet-stream")},
        ).status_code == 400
        assert admin.post(
            "/api/backup/upload",
            files={"backup": (f"{DB_T}_fake.sql", b"DROP TABLE usuarios;", "text/plain")},
        ).status_code == 400

        nombre = f"{DB_T}_up_{unique_suffix()}.sql"
        contenido = b"-- Transalca backup\n-- Database: db_transalca_test\nSELECT 1;\n"
        ok = admin.post("/api/backup/upload", files={"backup": (nombre, contenido, "text/plain")})
        assert ok.status_code == 200, ok.text
        saved_name = ok.json()["filename"]
        try:
            assert any(b["filename"] == saved_name for b in admin.get("/api/backup/").json()["data"])
        finally:
            assert admin.delete(f"/api/backup/delete/{saved_name}").status_code == 200

    @pytest.mark.parametrize("nombre", [
        "no_es_sql.txt",
        "bad name.sql",
        "invalido;rm.sql",
        "respaldo$mal.sql",
    ])
    def test_nombre_invalido_devuelve_400(self, admin, nombre):
        assert admin.get(f"/api/backup/download/{nombre}").status_code == 400
        assert admin.delete(f"/api/backup/delete/{nombre}").status_code == 400

    def test_inexistente_y_restore_sin_archivo(self, admin):
        assert admin.get(f"/api/backup/download/{DB_T}_inexistente_999.sql").status_code == 404
        assert admin.delete(f"/api/backup/delete/{DB_T}_inexistente_999.sql").status_code == 404
        assert admin.post("/api/backup/restore", json={}).status_code == 400
        assert admin.post("/api/backup/restore", json={"filename": f"{DB_T}_noexiste.sql"}).status_code == 400

    def test_autorizacion_cliente_vendedor_y_anonimo(self, anon, cliente_compartido, vendedor):
        assert anon.get("/api/backup/").status_code == 401
        assert cliente_compartido.get("/api/backup/").status_code == 403
        assert cliente_compartido.post("/api/backup/create").status_code == 403
        assert vendedor.post("/api/backup/create").status_code == 403
        assert vendedor.post("/api/backup/restore", json={"filename": "x.sql"}).status_code == 403
