from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


class TestInterfazRespaldos:
    def test_respaldos_cargar_vista_y_botones_principales(self, admin_web):
        admin_web.ir("/admin/backup")
        assert "Gestionar Respaldos" in admin_web.esperar("h4").text
        WebDriverWait(admin_web.d, 15).until(lambda d: d.find_element(By.ID, "backupBody").is_displayed())
        assert admin_web.boton("Crear Respaldo").is_displayed()
        assert admin_web.boton("Importar Respaldo").is_displayed()

    def test_respaldos_muestra_exportar_reporte(self, admin_web):
        admin_web.ir("/admin/backup")
        boton = admin_web.boton("Exportar Reporte")
        assert boton.is_displayed() and boton.is_enabled()

    def test_respaldos_verificar_input_importacion_y_tabla(self, admin_web):
        admin_web.ir("/admin/backup")
        WebDriverWait(admin_web.d, 15).until(lambda d: d.find_element(By.ID, "backupBody").is_displayed())
        inp = admin_web.d.find_element(By.ID, "restoreFileInput")
        assert inp.get_attribute("type") == "file"

    def test_respaldos_crear_y_eliminar_respaldo(self, admin_web):
        admin_web.ir("/admin/backup")
        WebDriverWait(admin_web.d, 15).until(lambda d: d.find_element(By.ID, "backupBody").is_displayed())
        admin_web.clic(admin_web.boton("Crear Respaldo"))
        admin_web.esperar_toast("success", segundos=30)
        WebDriverWait(admin_web.d, 15).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, "#backupBody button[title='Eliminar Respaldo']")) >= 1
        )
        admin_web.d.execute_script("document.querySelectorAll('.toast-custom').forEach(t => t.remove());")
        admin_web.clic(admin_web.esperar("#backupBody button[title='Eliminar Respaldo']"))
        admin_web.clic(admin_web.esperar(".swal2-confirm"))
        admin_web.esperar_toast("success")

    def test_respaldos_menu_exportar_reporte(self, admin_web):
        admin_web.ir("/admin/backup")
        admin_web.clic(admin_web.boton("Exportar Reporte"))
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".dropdown-menu.show .dropdown-item")) >= 3
        )
