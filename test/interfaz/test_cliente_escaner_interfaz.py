from selenium.webdriver.common.by import By


class TestInterfazClienteEscaner:
    def test_cliente_escaner_cargar_vista_y_controles(self, cliente_web):
        cliente_web.ir("/client/scanner")
        assert "Escaner" in cliente_web.d.page_source or "Escáner" in cliente_web.d.page_source
        assert cliente_web.esperar("#qrInput").is_displayed()
        assert cliente_web.boton("Procesar").is_displayed()
        assert cliente_web.boton("Iniciar camara").is_displayed()

    def test_cliente_escaner_procesar_codigo_ingresado(self, cliente_web):
        cliente_web.ir("/scanner")
        cliente_web.escribir("#qrInput", "QR-PRUEBA-SELENIUM")
        cliente_web.clic(cliente_web.boton("Procesar"))
        assert cliente_web.d.find_element(By.ID, "qrInput").get_attribute("value") == "QR-PRUEBA-SELENIUM"

    def test_cliente_qr_scan_redirige_a_escaner(self, cliente_web):
        cliente_web.ir("/client/qr_scan")
        cliente_web.esperar_url("/scanner")
        assert cliente_web.esperar("#qrInput").is_displayed()
