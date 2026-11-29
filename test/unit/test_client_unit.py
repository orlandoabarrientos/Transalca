import pytest
from model.client_model import ClientModel
from config.validation import ValidationError


class FakeCursor:
    def __init__(self):
        self.lastrowid = 1
        self.queries = []

    def execute(self, sql, params=None):
        self.queries.append((sql, params))


class FakeConnection:
    def __init__(self):
        self.cursor_obj = FakeCursor()
        self.begun = False
        self.committed = False
        self.rolled_back = False

    def begin(self):
        self.begun = True

    def cursor(self):
        return self.cursor_obj

    def commit(self):
        self.committed = True

    def rollback(self):
        self.rolled_back = True


@pytest.fixture
def mock_client_db(monkeypatch):
    fake_conn = FakeConnection()
    monkeypatch.setattr(ClientModel, "_get_by_cedula", lambda self, cedula: None)
    monkeypatch.setattr(
        ClientModel,
        "email_exists_globally",
        lambda self, email, exclude=None: False,
    )
    monkeypatch.setattr(ClientModel, "_user_by_cedula", lambda self, cedula: None)
    monkeypatch.setattr(ClientModel, "_set_session_variables", lambda self, cursor: None)
    monkeypatch.setattr(ClientModel, "con_transalca", lambda self: fake_conn)
    return fake_conn


class TestEscenarioRegistroClienteUnitario:
    """Escenario: Registro de cliente en ClientModel (sin conexión a BD)."""

    def test_caso_1_todos_los_datos_buenos(self, mock_client_db):
        datos_validos = {
            "cedula": "V-29876543",
            "nombre": "Carlos",
            "apellido": "Mendoza",
            "telefono": "04121234567",
            "email": "carlos.mendoza@correo.com",
            "direccion": "Av. Venezuela con Calle 20",
            "tipo_cliente": "natural",
            "origen_registro": "admin",
        }

        modelo = ClientModel()
        resultado = modelo.ejecutar("create", datos_validos)

        assert resultado["cedula"] == "V-29876543"
        assert resultado["reactivated"] is False
        assert mock_client_db.begun is True
        assert mock_client_db.committed is True
        assert mock_client_db.rolled_back is False
        assert len(mock_client_db.cursor_obj.queries) == 2

    def test_caso_2_todos_los_campos_vacios(self, mock_client_db):
        datos_vacios = {
            "cedula": "",
            "nombre": "",
            "apellido": "",
            "telefono": "",
            "email": "",
            "direccion": "",
            "tipo_cliente": "",
        }

        modelo = ClientModel()
        with pytest.raises(ValidationError) as exc_info:
            modelo.ejecutar("create", datos_vacios)

        errores = exc_info.value.errors
        assert "nombre" in errores
        assert "cedula" in errores
        assert mock_client_db.committed is False

    def test_caso_3_campos_invalidos(self, mock_client_db):
        datos_invalidos = {
            "cedula": "Z-ABC123",
            "nombre": "C4rl0s@@",
            "apellido": "M3nd0z4##",
            "telefono": "abc-no-es-telefono",
            "email": "correo-sin-arroba",
            "direccion": "Esta direccion supera ampliamente el limite de cuarenta caracteres permitidos",
            "tipo_cliente": "natural",
        }

        modelo = ClientModel()
        with pytest.raises(ValidationError) as exc_info:
            modelo.ejecutar("create", datos_invalidos)

        errores = exc_info.value.errors
        for campo in ("cedula", "nombre", "apellido", "telefono", "email", "direccion"):
            assert campo in errores, f"Se esperaba error de validación en '{campo}'"
        assert mock_client_db.committed is False