import pytest
from unittest.mock import patch


class TestSucursalController:

    @patch("model.sucursal_model.SucursalModel._get_all")
    def test_get_all_sucursales(self, mock_get_all, auth_client):
        mock_get_all.return_value = [
            {"id": 1, "nombre": "Sucursal Centro", "direccion": "Av. Vargas"}
        ]
        response = auth_client.get('/api/sucursales/')
        json_data = response.get_json()

        assert response.status_code == 200
        assert json_data["status"] == "success"
        assert len(json_data["data"]) == 1

    @patch("model.sucursal_model.SucursalModel._get_active")
    def test_get_active_sucursales(self, mock_get_active, client):
        mock_get_active.return_value = [
            {"id": 1, "nombre": "Sucursal Centro"}
        ]
        response = client.get('/api/sucursales/active')
        json_data = response.get_json()

        assert response.status_code == 200
        assert json_data["status"] == "success"
        assert len(json_data["data"]) == 1

    @patch("model.sucursal_model.SucursalModel._get_by_id")
    def test_get_one_sucursal_found(self, mock_get_by_id, auth_client):
        mock_get_by_id.return_value = {"id": 1, "nombre": "Sucursal Centro"}
        response = auth_client.get('/api/sucursales/1')
        json_data = response.get_json()

        assert response.status_code == 200
        assert json_data["status"] == "success"
        assert json_data["data"]["id"] == 1

    @patch("model.sucursal_model.SucursalModel._get_by_id")
    def test_get_one_sucursal_not_found(self, mock_get_by_id, auth_client):
        mock_get_by_id.return_value = None
        response = auth_client.get('/api/sucursales/999')
        json_data = response.get_json()

        assert response.status_code == 404
        assert json_data["status"] == "error"

    def test_create_unauthorized_fails(self, client):
        response = client.post('/api/sucursales/', json={
            "nombre": "Sucursal Centro",
            "direccion": "Av. Vargas"
        })
        json_data = response.get_json()

        assert response.status_code == 401
        assert json_data["status"] == "error"
        assert response.get_json() == {"status": "error", "message": "Debe iniciar sesion."}

    @patch("model.sucursal_model.SucursalModel._create")
    def test_create_authorized_success(self, mock_create, auth_client):
        mock_create.return_value = 1
        response = auth_client.post('/api/sucursales/', json={
            "nombre": "Sucursal Centro",
            "direccion": "Av. Vargas"
        })
        json_data = response.get_json()

        assert response.status_code == 200
        assert json_data["status"] == "success"
        assert json_data["id"] == 1

    @patch("model.sucursal_model.SucursalModel._get_by_id", return_value={"id": 1})
    @patch("model.sucursal_model.SucursalModel._soft_delete")
    def test_delete_sucursal_success(self, mock_soft_delete, mock_get, auth_client):
        mock_soft_delete.return_value = 1
        response = auth_client.delete('/api/sucursales/1')
        json_data = response.get_json()

        assert response.status_code == 200
        assert json_data["status"] == "success"
        mock_soft_delete.assert_called_once()


class TestSucursalInexistente:

    @pytest.mark.parametrize("method, path", [("DELETE", "/api/sucursales/999"), ("PUT", "/api/sucursales/999/toggle")])
    @patch("model.sucursal_model.SucursalModel._toggle_estado")
    @patch("model.sucursal_model.SucursalModel._get_by_id", return_value=None)
    def test_sucursal_inexistente_devuelve_404(self, mock_get, mock_toggle, auth_client, method, path):
        assert auth_client.open(path, method=method).status_code == 404
        mock_toggle.assert_not_called()
