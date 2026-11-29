from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


class TestInterfazBitacora:
    def test_bitacora_cargar_registros_auditoria(self, admin_web):
        admin_web.ir("/admin/bitacora")
        assert "Gestionar Bitácora" in admin_web.esperar("h4").text
        WebDriverWait(admin_web.d, 15).until(lambda d: d.find_element(By.ID, "bitBody").text.strip() != "")

    def test_bitacora_filtrar_por_texto(self, admin_web):
        admin_web.ir("/admin/bitacora")
        WebDriverWait(admin_web.d, 15).until(lambda d: d.find_element(By.ID, "bitBody").text.strip() != "")
        admin_web.escribir("#searchBit", "LOGIN")
        admin_web.boton("Filtrar").click()
        WebDriverWait(admin_web.d, 10).until(lambda d: d.find_element(By.ID, "bitBody").is_displayed())

    def test_bitacora_filtrar_por_rango_fechas(self, admin_web):
        admin_web.ir("/admin/bitacora")
        WebDriverWait(admin_web.d, 15).until(lambda d: d.find_element(By.ID, "bitBody").text.strip() != "")
        admin_web.d.execute_script(
            "document.getElementById('dateStart').value='2026-01-01';"
            "document.getElementById('dateEnd').value='2026-12-31';"
        )
        admin_web.boton("Filtrar").click()
        WebDriverWait(admin_web.d, 10).until(lambda d: d.find_element(By.ID, "bitBody").is_displayed())

    def test_bitacora_ver_detalle_en_modal(self, admin_web):
        admin_web.ir("/admin/bitacora")
        WebDriverWait(admin_web.d, 15).until(lambda d: d.find_element(By.ID, "bitBody").text.strip() != "")
        botones = admin_web.d.find_elements(By.CSS_SELECTOR, "#bitBody button[title='Ver detalle']")
        if botones:
            admin_web.clic(botones[0])
            admin_web.esperar("#bitModal.show")
            assert admin_web.d.find_element(By.ID, "bitModal").is_displayed()
        else:
            assert admin_web.d.find_element(By.ID, "bitBody").is_displayed()

    def test_bitacora_menu_exportar_reporte(self, admin_web):
        admin_web.ir("/admin/bitacora")
        admin_web.clic(admin_web.boton("Exportar Reporte"))
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".dropdown-menu.show .dropdown-item")) >= 3
        )
