import pytest
from unittest.mock import patch


class TestUserController:

    def test_get_all_unauthorized_fails(self, client):
        response = client.get('/api/users/')
        json_data = response.get_json()

        assert response.status_code == 401
        assert json_data["status"] == "error"
        assert response.get_json() == {"status": "error", "message": "Debe iniciar sesion."}

    @patch("model.user_model.UserModel._get_all")
    def test_get_all_authorized_success(self, mock_get_all, auth_client):
        mock_get_all.return_value = [
            {"id": 1, "nombre": "María", "apellido": "Delgado", "email": "maria@ejemplo.com"}
        ]
        response = auth_client.get('/api/users/')
        json_data = response.get_json()

        assert response.status_code == 200
        assert json_data["status"] == "success"
        assert len(json_data["data"]) == 1

    @patch("model.user_model.UserModel._get_user_roles")
    @patch("model.user_model.UserModel._get_by_id")
    def test_get_one_user_found(self, mock_get_by_id, mock_get_user_roles, auth_client):
        mock_get_by_id.return_value = {"id": 1, "nombre": "María", "apellido": "Delgado"}
        mock_get_user_roles.return_value = [{"id": 1, "nombre": "Administrador"}]

        response = auth_client.get('/api/users/1')
        json_data = response.get_json()

        assert response.status_code == 200
        assert json_data["status"] == "success"
        assert json_data["data"]["id"] == 1
        assert len(json_data["data"]["roles"]) == 1

    @patch("model.user_model.UserModel._get_by_id")
    def test_get_one_user_not_found(self, mock_get_by_id, auth_client):
        mock_get_by_id.return_value = None
        response = auth_client.get('/api/users/999')
        json_data = response.get_json()

        assert response.status_code == 404
        assert json_data["status"] == "error"

    @patch("model.user_model.UserModel._search")
    def test_search_users(self, mock_search, auth_client):
        mock_search.return_value = [{"id": 1, "nombre": "María"}]
        response = auth_client.get('/api/users/search?q=maria')
        json_data = response.get_json()

        assert response.status_code == 200
        assert json_data["status"] == "success"
        assert len(json_data["data"]) == 1

    @patch("model.user_model.UserModel._get_user_roles", return_value=[])
    @patch("model.user_model.UserModel._get_by_id", return_value={"id": 5})
    @patch("model.user_model.UserModel._soft_delete")
    def test_delete_user_last_admin_protection(self, mock_soft_delete, mock_get, mock_roles, auth_client):
        mock_soft_delete.return_value = False
        response = auth_client.delete('/api/users/5')
        json_data = response.get_json()

        assert response.status_code == 400
        assert json_data["status"] == "error"
        assert "ultimo administrador" in json_data["message"].lower()

    @patch("model.user_model.UserModel._get_user_roles", return_value=[])
    @patch("model.user_model.UserModel._get_by_id", return_value={"id": 2})
    @patch("model.user_model.UserModel._soft_delete")
    def test_delete_user_success(self, mock_soft_delete, mock_get, mock_roles, auth_client):
        mock_soft_delete.return_value = True
        response = auth_client.delete('/api/users/2')
        json_data = response.get_json()

        assert response.status_code == 200
        assert json_data["status"] == "success"
        mock_soft_delete.assert_called_once()


class TestAdministradoresProtegidos:

    @pytest.mark.parametrize("ruta,metodo,cuerpo", [
        ("/api/users/7", "delete", None),
        ("/api/users/7/status", "put", {"estado": 0}),
        ("/api/users/7", "put", {"rol_id": 2}),
    ])
    @patch("model.user_model.UserModel._update_user")
    @patch("model.user_model.UserModel._update_status")
    @patch("model.user_model.UserModel._soft_delete")
    @patch("model.user_model.UserModel._get_user_roles", return_value=[{"id": 1, "nombre": "Administrador"}])
    @patch("model.user_model.UserModel._get_by_id", return_value={"id": 7})
    def test_un_admin_no_toca_a_otro_admin(self, mock_get, mock_roles, mock_delete, mock_status, mock_update, auth_client, ruta, metodo, cuerpo):
        response = getattr(auth_client, metodo)(ruta, json=cuerpo)
        assert response.status_code == 403
        mock_delete.assert_not_called()
        mock_status.assert_not_called()
        mock_update.assert_not_called()

    @patch("model.user_model.UserModel._soft_delete", return_value=True)
    @patch("model.user_model.UserModel._role_has_reserved", return_value=True)
    @patch("model.user_model.UserModel._get_user_roles", return_value=[{"id": 5, "nombre": "Superusuario"}])
    @patch("model.user_model.UserModel._get_by_id", return_value={"id": 7})
    def test_un_admin_no_elimina_al_superusuario(self, mock_get, mock_roles, mock_reserved, mock_delete, auth_client):
        assert auth_client.delete("/api/users/7").status_code == 403
        mock_delete.assert_not_called()

    @patch("model.user_model.UserModel._soft_delete", return_value=True)
    @patch("model.user_model.UserModel._get_user_roles", return_value=[{"id": 1, "nombre": "Administrador"}])
    @patch("model.user_model.UserModel._get_by_id", return_value={"id": 7})
    def test_el_superusuario_si_elimina_a_un_admin(self, mock_get, mock_roles, mock_delete, auth_superusuario):
        assert auth_superusuario.delete("/api/users/7").status_code == 200
        mock_delete.assert_called_once()


class TestEliminacionDeUsuarios:

    @patch("model.user_model.UserModel._soft_delete")
    @patch("model.user_model.UserModel._get_by_id", return_value=None)
    def test_usuario_inexistente_devuelve_404(self, mock_get, mock_delete, auth_client):
        assert auth_client.delete('/api/users/999').status_code == 404
        assert auth_client.put('/api/users/999/status', json={"estado": 0}).status_code == 404
        mock_delete.assert_not_called()

    @patch("model.user_model.UserModel._update_status")
    @patch("model.user_model.UserModel._soft_delete")
    @patch("model.user_model.UserModel._get_by_id", return_value={"id": 1})
    def test_no_puede_eliminarse_ni_desactivarse_a_si_mismo(self, mock_get, mock_delete, mock_status, auth_client):
        assert auth_client.delete('/api/users/1').status_code == 400
        assert auth_client.put('/api/users/1/status', json={"estado": 0}).status_code == 400
        mock_delete.assert_not_called()
        mock_status.assert_not_called()
