from selenium.webdriver.support.ui import WebDriverWait


class TestInterfazClienteBitacoraVehiculo:
    def test_cliente_bitacora_vehiculo_cargar_vista(self, cliente_web):
        cliente_web.ir("/client/vehicle_log")
        WebDriverWait(cliente_web.d, 15).until(
            lambda d: "Bitacora" in d.page_source or "Bitácora" in d.page_source
        )
        assert "/client/vehicle_log" in cliente_web.d.current_url
