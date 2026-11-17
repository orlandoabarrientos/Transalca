import pytest
from unittest.mock import patch


class TestScannerController:

    def test_scan_qr_unauthorized_fails(self, client):
        response = client.post('/api/scanner/scan', json={"raw": "15"})
        json_data = response.get_json()

        assert response.status_code == 401
        assert json_data["status"] == "error"
        assert response.get_json() == {"status": "error", "message": "Debe iniciar sesion."}

    @patch("model.scanner_model.ScannerModel._process_scan_for_employee")
    @patch("model.scanner_model.ScannerModel._resolve_qr_from_raw")
    def test_scan_qr_employee_success(
        self, mock_resolve, mock_process_employee, auth_employee_client
    ):
        mock_resolve.return_value = ({"id": 15, "tipo": "pago", "utilidad": "factura"}, None)
        mock_process_employee.return_value = {
            "mode": "factura_validada",
            "message": "Factura valida",
            "order": {"id": 10}
        }

        response = auth_employee_client.post('/api/scanner/scan', json={"raw": "15"})
        json_data = response.get_json()

        assert response.status_code == 200
        assert json_data["status"] == "success"
        assert json_data["data"]["mode"] == "factura_validada"

    def test_promotions_regular_client_denied(self, auth_client_user):
        response = auth_client_user.get('/api/scanner/promotions')
        json_data = response.get_json()

        assert response.status_code == 403
        assert json_data["status"] == "error"
        assert "solo empleados" in json_data["message"].lower()

    @patch("model.scanner_model.ScannerModel._get_active_promotions")
    def test_promotions_employee_authorized_success(self, mock_get_promos, auth_employee_client):
        mock_get_promos.return_value = [
            {"id": 1, "nombre": "Promo 5to Cambio", "puntos_requeridos": 5}
        ]
        response = auth_employee_client.get('/api/scanner/promotions')
        json_data = response.get_json()

        assert response.status_code == 200
        assert json_data["status"] == "success"
        assert len(json_data["data"]) == 1

    @patch("model.scanner_model.ScannerModel._create_validation_request")
    @patch("model.scanner_model.ScannerModel._pending_validation_for_order")
    @patch("model.scanner_model.ScannerModel._latest_comprobante")
    @patch("model.scanner_model.ScannerModel._get_order_basic")
    def test_solicitar_validacion_success(
        self, mock_get_order, mock_latest_comp, mock_pending, mock_create_req, auth_client_user
    ):
        mock_get_order.return_value = {"id": 10, "cliente_cedula": "V-12345678"}
        mock_latest_comp.return_value = {"id_comprobante_pago": 100}
        mock_pending.return_value = None
        mock_create_req.return_value = 1

        response = auth_client_user.post('/api/scanner/solicitar-validacion', json={"orden_id": 10})
        json_data = response.get_json()

        assert response.status_code == 200
        assert json_data["status"] == "success"
        assert "solicitud de validacion enviada" in json_data["message"].lower()

    @patch("model.scanner_model.ScannerModel._get_pending_validations")
    def test_get_solicitudes_pendientes_employee_success(
        self, mock_get_pending, auth_employee_client
    ):
        mock_get_pending.return_value = []
        response = auth_employee_client.get('/api/scanner/solicitudes-pendientes')
        json_data = response.get_json()

        assert response.status_code == 200
        assert json_data["status"] == "success"

    @patch("model.notification_model.NotificationModel.ejecutar")
    @patch("model.payment_model.PaymentModel._approve", return_value=True)
    @patch("model.payment_model.PaymentModel._get_by_id", return_value={"id": 100, "estado": "pendiente"})
    @patch("model.scanner_model.ScannerModel._order_client_cedula")
    @patch("model.scanner_model.ScannerModel._set_validation_status")
    @patch("model.scanner_model.ScannerModel._get_validation_by_id")
    def test_responder_validacion_aprobar_success(
        self, mock_get_val, mock_set_val_status, mock_order_client, mock_get_comp,
        mock_approve, mock_notif, auth_employee_client
    ):
        mock_get_val.return_value = {"id": 1, "orden_venta_id": 10, "comprobante_pago_id": 100, "tipo": "validar_pago", "estado": "pendiente"}
        mock_order_client.return_value = {"cliente_cedula": "V-12345678"}

        response = auth_employee_client.post('/api/scanner/responder-validacion', json={
            "solicitud_id": 1,
            "respuesta": "aprobar"
        })
        json_data = response.get_json()

        assert response.status_code == 200
        assert json_data["status"] == "success"
        assert "aprobada con exito" in json_data["message"].lower()

    @patch("model.payment_model.PaymentModel._approve", return_value=True)
    @patch("model.payment_model.PaymentModel._get_by_id", return_value={"id": 100, "estado": "pendiente"})
    @patch("model.scanner_model.ScannerModel._order_client_cedula", return_value=None)
    @patch("model.scanner_model.ScannerModel._set_validation_status")
    @patch("model.scanner_model.ScannerModel._get_validation_by_id")
    def test_aprobar_desde_el_escaner_usa_las_reglas_de_pagos(
        self, mock_get_val, mock_set_val_status, mock_order_client, mock_get_comp, mock_approve, auth_employee_client
    ):
        mock_get_val.return_value = {"id": 1, "orden_venta_id": 10, "comprobante_pago_id": 100, "tipo": "validar_pago", "estado": "pendiente"}
        response = auth_employee_client.post('/api/scanner/responder-validacion', json={"solicitud_id": 1, "respuesta": "aprobar"})
        assert response.status_code == 200
        mock_approve.assert_called_once()
        assert mock_approve.call_args.args[0] == 100
        mock_set_val_status.assert_called_once_with(1, 'aprobada')

    @patch("model.payment_model.PaymentModel._approve", side_effect=ValueError("No hay existencias suficientes en una misma sucursal para completar la orden."))
    @patch("model.payment_model.PaymentModel._get_by_id", return_value={"id": 100, "estado": "pendiente"})
    @patch("model.scanner_model.ScannerModel._order_client_cedula", return_value=None)
    @patch("model.scanner_model.ScannerModel._set_validation_status")
    @patch("model.scanner_model.ScannerModel._get_validation_by_id")
    def test_aprobar_sin_existencias_devuelve_400_y_no_cierra_la_solicitud(
        self, mock_get_val, mock_set_val_status, mock_order_client, mock_get_comp, mock_approve, auth_employee_client
    ):
        mock_get_val.return_value = {"id": 1, "orden_venta_id": 10, "comprobante_pago_id": 100, "tipo": "validar_pago", "estado": "pendiente"}
        response = auth_employee_client.post('/api/scanner/responder-validacion', json={"solicitud_id": 1, "respuesta": "aprobar"})
        assert response.status_code == 400
        assert "existencias" in response.get_json()["message"]
        mock_set_val_status.assert_not_called()

    @patch("model.scanner_model.ScannerModel._get_validation_by_id")
    def test_una_solicitud_ya_respondida_no_se_procesa_otra_vez(self, mock_get_val, auth_employee_client):
        mock_get_val.return_value = {"id": 1, "orden_venta_id": 10, "comprobante_pago_id": 100, "tipo": "validar_pago", "estado": "aprobada"}
        response = auth_employee_client.post('/api/scanner/responder-validacion', json={"solicitud_id": 1, "respuesta": "rechazar"})
        assert response.status_code == 400

    @pytest.mark.parametrize("payload", [
        {"solicitud_id": {"a": 1}, "respuesta": "aprobar"},
        {"solicitud_id": 1, "respuesta": "quizas"},
        {"solicitud_id": True, "respuesta": "aprobar"},
    ])
    def test_respuesta_con_datos_invalidos_devuelve_400(self, auth_employee_client, payload):
        assert auth_employee_client.post('/api/scanner/responder-validacion', json=payload).status_code == 400

    @pytest.mark.parametrize("raw", [1.5, True, ["x"], {"a": 1}])
    def test_escanear_un_codigo_no_textual_devuelve_400(self, auth_employee_client, raw):
        assert auth_employee_client.post('/api/scanner/scan', json={"raw": raw}).status_code == 400

    def test_empleado_sin_permiso_de_pagos_no_ve_las_solicitudes(self, client):
        with client.session_transaction() as sess:
            sess.update(user_id=7, user_cedula="V-7", user_tipo="mecanico", roles=["Mecanico"], permisos={"servicios": {"leer": 1}})
        assert client.get('/api/scanner/solicitudes-pendientes').status_code == 403
        assert client.post('/api/scanner/responder-validacion', json={"solicitud_id": 1, "respuesta": "aprobar"}).status_code == 403
