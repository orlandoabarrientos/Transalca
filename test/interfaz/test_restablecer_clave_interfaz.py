from selenium.webdriver.common.by import By


class TestInterfazRestablecerClave:
    def test_restablecer_clave_sin_token_redirige_a_login(self, web):
        web.ir("/auth/reset")
        web.esperar_url("/auth/login")
        assert web.esperar("#loginForm").is_displayed()

    def test_restablecer_clave_con_token_muestra_formulario(self, web):
        web.ir("/auth/reset?token=token_prueba_selenium")
        assert web.esperar("#resetForm").is_displayed()
        assert web.esperar("#resetPassword").get_attribute("type") == "password"
        assert web.esperar("#resetConfirmPassword").get_attribute("type") == "password"
        assert web.d.find_element(By.CSS_SELECTOR, "#resetForm button[type=submit]").is_displayed()

    def test_restablecer_clave_rechaza_claves_distintas(self, web):
        web.ir("/auth/reset?token=token_prueba_selenium")
        web.escribir("#resetPassword", "ClaveValida9!")
        web.escribir("#resetConfirmPassword", "OtraClaveDistinta9!")
        web.clic(web.d.find_element(By.CSS_SELECTOR, "#resetForm button[type=submit]"))
        assert "/auth/reset" in web.d.current_url
