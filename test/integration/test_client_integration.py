import pytest

ENDPOINT = "/api/clients/"
CEDULA_VALIDA = "V-29876543"
EMAIL_VALIDO = "carlos.mendoza.test@correo.com"
CEDULA_INVALIDA = "Z-ABC123"


def _limpiar_clientes_prueba(db):
    """Elimina los clientes usados en estas pruebas para mantener limpia la BD de test."""
    with db["transalca"].cursor() as cursor:
        cursor.execute(
            "SELECT id_cliente FROM cliente WHERE identificador_cliente IN (%s, %s) OR correo_cliente = %s",
            (CEDULA_VALIDA, CEDULA_INVALIDA, EMAIL_VALIDO),
        )
        rows = cursor.fetchall()
        for row in rows:
            cid = row["id_cliente"]
            cursor.execute("DELETE FROM cliente_natural WHERE id_cliente = %s", (cid,))
            cursor.execute("DELETE FROM cliente_juridico WHERE id_cliente = %s", (cid,))
            cursor.execute("DELETE FROM cliente WHERE id_cliente = %s", (cid,))


@pytest.fixture
def admin_client(flask_app, db):
    """Cliente Flask autenticado con un usuario empleado/admin sembrado en db_mantenimiento_test."""
    _limpiar_clientes_prueba(db)

    with db["mantenimiento"].cursor() as cursor:
        cursor.execute(
            "SELECT id, cedula, nombre, apellido, email, tipo "
            "FROM usuarios "
            "WHERE tipo IN ('admin', 'empleado', 'vendedor', 'mecanico', 'soporte') AND estado = 1 "
            "LIMIT 1"
        )
        staff_user = cursor.fetchone()

    assert staff_user is not None, "No se encontró un usuario empleado/admin en db_mantenimiento_test."

    with flask_app.test_client() as client:
        with client.session_transaction() as sess:
            sess["user_id"] = staff_user["id"]
            sess["user_cedula"] = staff_user["cedula"]
            sess["user_nombre"] = staff_user["nombre"]
            sess["user_apellido"] = staff_user["apellido"]
            sess["user_email"] = staff_user["email"]
            sess["user_tipo"] = staff_user["tipo"]
            sess["roles"] = ["Administrador"]
        yield client

    _limpiar_clientes_prueba(db)


class TestEscenarioRegistroClienteIntegracion:
    """Escenario: Registro de cliente vía POST /api/clients/ integrado con MySQL de pruebas."""

    def test_caso_1_todos_los_datos_buenos(self, admin_client, db):
        payload = {
            "cedula": CEDULA_VALIDA,
            "nombre": "Carlos",
            "apellido": "Mendoza",
            "telefono": "04121234567",
            "email": EMAIL_VALIDO,
            "direccion": "Av. Venezuela con Calle 20",
            "tipo_cliente": "natural",
            "origen_registro": "admin",
        }

        response = admin_client.post(ENDPOINT, json=payload)
        body = response.get_json()

        assert response.status_code == 201
        assert body["status"] == "success"
        assert body["message"] == "Cliente registrado correctamente."
        assert body["id"] == CEDULA_VALIDA

        # Verifica persistencia real en db_transalca_test
        with db["transalca"].cursor() as cursor:
            cursor.execute(
                "SELECT c.id_cliente, c.nombre_cliente, c.apellido_cliente, c.correo_cliente, "
                "c.tipo_cliente, c.estado, n.origen_registro "
                "FROM cliente c "
                "INNER JOIN cliente_natural n ON n.id_cliente = c.id_cliente "
                "WHERE c.identificador_cliente = %s",
                (CEDULA_VALIDA,),
            )
            registro = cursor.fetchone()

        assert registro is not None
        assert registro["nombre_cliente"] == "Carlos"
        assert registro["apellido_cliente"] == "Mendoza"
        assert registro["correo_cliente"] == EMAIL_VALIDO
        assert registro["tipo_cliente"] == "natural"
        assert registro["estado"] == 1
        assert registro["origen_registro"] == "admin"

    def test_caso_2_todos_los_campos_vacios(self, admin_client, db):
        payload = {
            "cedula": "",
            "nombre": "",
            "apellido": "",
            "telefono": "",
            "email": "",
            "direccion": "",
            "tipo_cliente": "",
        }

        response = admin_client.post(ENDPOINT, json=payload)
        body = response.get_json()

        assert response.status_code == 400
        assert body["status"] == "error"
        assert "errors" in body
        assert "nombre" in body["errors"]
        assert "cedula" in body["errors"]

        # Verifica que no se haya insertado ningún cliente con cédula vacía
        with db["transalca"].cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS total FROM cliente WHERE identificador_cliente = ''")
            assert cursor.fetchone()["total"] == 0

    def test_caso_3_campos_invalidos(self, admin_client, db):
        payload = {
            "cedula": CEDULA_INVALIDA,
            "nombre": "C4rl0s@@",
            "apellido": "M3nd0z4##",
            "telefono": "abc-no-es-telefono",
            "email": "correo-sin-arroba",
            "direccion": "Esta direccion supera ampliamente el limite de cuarenta caracteres permitidos",
            "tipo_cliente": "natural",
        }

        response = admin_client.post(ENDPOINT, json=payload)
        body = response.get_json()

        assert response.status_code == 400
        assert body["status"] == "error"
        assert "errors" in body
        for campo in ("cedula", "nombre", "apellido", "telefono", "email", "direccion"):
            assert campo in body["errors"], f"Faltó error de validación en '{campo}'"

        # Verifica que no se haya guardado nada con la cédula inválida
        with db["transalca"].cursor() as cursor:
            cursor.execute(
                "SELECT id_cliente FROM cliente WHERE identificador_cliente = %s",
                (CEDULA_INVALIDA,),
            )
            assert cursor.fetchone() is None