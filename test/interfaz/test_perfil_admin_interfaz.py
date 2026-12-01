from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


class TestInterfazPerfilAdmin:
    def test_perfil_admin_cargar_formularios_datos_y_clave(self, admin_web):
        admin_web.ir("/admin/profile")
        assert "Gestionar Mi Perfil" in admin_web.esperar("h4").text
        WebDriverWait(admin_web.d, 15).until(lambda d: d.find_element(By.ID, "nombre").get_attribute("value") != "")
        assert admin_web.esperar("#profileForm").is_displayed()
        assert admin_web.esperar("#telefono_prefijo").is_displayed()
        assert admin_web.esperar("#telefono").is_displayed()
        assert admin_web.esperar("#passwordForm").is_displayed()

    def test_perfil_admin_actualizar_direccion(self, admin_web):
        admin_web.ir("/admin/profile")
        WebDriverWait(admin_web.d, 15).until(lambda d: d.find_element(By.ID, "nombre").get_attribute("value") != "")
        admin_web.escribir_telefono("#telefono_prefijo", "#telefono", "0424", "1234567")
        admin_web.escribir("#direccion", "Barquisimeto Sede Central")
        guardar = admin_web.boton("Guardar Cambios")
        WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
        admin_web.clic(guardar)
        admin_web.esperar_toast("success")

    def test_perfil_admin_rechaza_clave_actual_incorrecta(self, admin_web):
        admin_web.ir("/admin/profile")
        admin_web.escribir("#old_password", "ClaveErronea99!")
        admin_web.escribir("#new_password", "NuevaClaveSegura9!")
        admin_web.escribir("#confirm_password", "NuevaClaveSegura9!")
        admin_web.clic(admin_web.boton("Cambiar Contraseña"))
        admin_web.esperar_toast("error")
        assert "/admin/profile" in admin_web.d.current_url
