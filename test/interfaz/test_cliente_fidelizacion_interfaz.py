from selenium.webdriver.support.ui import WebDriverWait


class TestInterfazClienteFidelizacion:
    def test_cliente_fidelizacion_muestra_programa(self, cliente_web):
        cliente_web.ir("/client/my_loyalty")
        WebDriverWait(cliente_web.d, 15).until(
            lambda d: "Fidelizacion" in d.page_source or "Fidelización" in d.page_source
        )
        assert "/client/my_loyalty" in cliente_web.d.current_url
