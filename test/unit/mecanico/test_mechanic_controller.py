import pytest
from unittest.mock import patch


@pytest.fixture
def auth_client(client):
    with client.session_transaction() as sess:
        sess['user_id'] = 1
        sess['user_cedula'] = 'V-12345678'
        sess['user_tipo'] = 'admin'
        sess['roles'] = ['Administrador']
    return client


class TestMechanicController:

    @patch("model.mechanic_model.MechanicModel._get_all")
    def test_get_all_mechanics(self, mock_get_all, auth_client):
        mock_get_all.return_value = [
            {"cedula": "V-12345678", "nombre": "Carlos", "apellido": "Pérez"}
        ]
        response = auth_client.get('/api/mechanics/')
        json_data = response.get_json()

        assert response.status_code == 200
        assert json_data["status"] == "success"
        assert len(json_data["data"]) == 1

    @patch("model.mechanic_model.MechanicModel._get_by_cedula")
    def test_get_one_mechanic_found(self, mock_get_by_cedula, auth_client):
        mock_get_by_cedula.return_value = {"cedula": "V-12345678", "nombre": "Carlos"}
        response = auth_client.get('/api/mechanics/V-12345678')
        json_data = response.get_json()

        assert response.status_code == 200
        assert json_data["status"] == "success"
        assert json_data["data"]["cedula"] == "V-12345678"

    @patch("model.mechanic_model.MechanicModel._get_by_cedula")
    def test_get_one_mechanic_not_found(self, mock_get_by_cedula, auth_client):
        mock_get_by_cedula.return_value = None
        response = auth_client.get('/api/mechanics/V-99999999')
        json_data = response.get_json()

        assert response.status_code == 404
        assert json_data["status"] == "error"

    def test_create_unauthorized_fails(self, client):
        response = client.post('/api/mechanics/', data={
            "cedula": "V-12345678",
            "nombre": "Carlos",
            "apellido": "Pérez"
        })
        json_data = response.get_json()

        assert response.status_code == 401
        assert json_data["status"] == "error"
        assert response.get_json() == {"status": "error", "message": "Debe iniciar sesion."}

    @patch("model.mechanic_model.MechanicModel._create")
    @patch("model.mechanic_model.MechanicModel._get_by_cedula")
    def test_create_authorized_success(self, mock_get_by_cedula, mock_create, auth_client):
        mock_get_by_cedula.return_value = None
        mock_create.return_value = "V-12345678"

        response = auth_client.post('/api/mechanics/', data={
            "cedula": "V-12345678",
            "nombre": "Carlos",
            "apellido": "Pérez"
        })
        json_data = response.get_json()

        assert response.status_code == 200
        assert json_data["status"] == "success"
        assert json_data["cedula"] == "V-12345678"


class TestEliminarYModificarMecanicoInexistente:

    @patch("model.mechanic_model.MechanicModel._soft_delete")
    @patch("model.mechanic_model.MechanicModel._get_by_cedula", return_value=None)
    def test_eliminar_mecanico_inexistente_devuelve_404(self, mock_get, mock_delete, auth_client):
        response = auth_client.delete("/api/mechanics/delete", json={"cedula": "V-99999999"})
        assert response.status_code == 404
        mock_delete.assert_not_called()

    @patch("model.mechanic_model.MechanicModel._soft_delete")
    def test_eliminar_sin_cedula_devuelve_400(self, mock_delete, auth_client):
        assert auth_client.delete("/api/mechanics/delete", json={}).status_code == 400
        mock_delete.assert_not_called()

    @patch("model.mechanic_model.MechanicModel._soft_delete", return_value=1)
    @patch("model.mechanic_model.MechanicModel._get_by_cedula", return_value={"cedula": "V-12345678"})
    def test_eliminar_mecanico_existente(self, mock_get, mock_delete, auth_client):
        assert auth_client.delete("/api/mechanics/delete", json={"cedula": "V-12345678"}).status_code == 200
        mock_delete.assert_called_once()

    @patch("model.mechanic_model.MechanicModel._update_mechanic")
    @patch("model.mechanic_model.MechanicModel._get_by_cedula", return_value=None)
    def test_modificar_mecanico_inexistente_devuelve_404(self, mock_get, mock_update, auth_client):
        response = auth_client.put("/api/mechanics/update", data={
            "old_cedula": "V-99999999", "cedula": "V-99999999", "nombre": "Pedro", "apellido": "Lopez",
        })
        assert response.status_code == 404
        mock_update.assert_not_called()
