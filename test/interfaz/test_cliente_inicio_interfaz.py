from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


class TestInterfazClienteInicio:
    def test_cliente_inicio_muestra_categorias_y_destacados(self, web):
        web.ir("/client/home")
        assert "TRANSALCA" in web.d.title.upper() or "repuestos" in web.d.page_source.lower()
        WebDriverWait(web.d, 15).until(lambda d: "Categorias" in d.page_source or "Categorías" in d.page_source)

    def test_asistente_virtual_abre_chat_y_responde(self, web):
        web.ir("/client/home")
        toggle = web.esperar("#chatToggleBtn")
        web.clic(toggle)
        web.esperar("#chatPanel")
        web.escribir("#chatInput", "Consultar productos")
        web.clic(web.esperar("#chatSendBtn"))
        WebDriverWait(web.d, 15).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, "#chatMessages > div")) >= 2
        )
