from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


class TestInterfazReportes:
    def test_reportes_cargar_tabla_y_aplicar_filtros(self, admin_web):
        admin_web.ir("/admin/reports")
        assert "Reportes" in admin_web.esperar("h4").text
        WebDriverWait(admin_web.d, 15).until(lambda d: d.find_element(By.ID, "reportBody").is_displayed())
        admin_web.boton("Filtrar").click()
        WebDriverWait(admin_web.d, 10).until(lambda d: d.find_element(By.ID, "reportBody").is_displayed())

    def test_reportes_abrir_modal_exportar_datos(self, admin_web):
        admin_web.ir("/admin/reports")
        admin_web.boton("Exportar Reporte").click()
        admin_web.esperar("#exportModal.show")
        assert admin_web.boton("Documento PDF").is_displayed()
        assert admin_web.boton("Hoja de Excel (.xlsx)").is_displayed()
        assert admin_web.boton("Archivo CSV Plano").is_displayed()

    def test_reportes_filtrar_por_fechas_y_busqueda(self, admin_web):
        admin_web.ir("/admin/reports")
        admin_web.esperar("#startDate")
        admin_web.d.execute_script(
            "document.getElementById('startDate').value='2026-01-01';"
            "document.getElementById('endDate').value='2026-12-31';"
        )
        admin_web.boton("Filtrar").click()
        WebDriverWait(admin_web.d, 10).until(lambda d: d.find_element(By.ID, "reportBody").is_displayed())
        assert admin_web.d.find_element(By.ID, "startDate").get_attribute("value") == "2026-01-01"

    def test_reportes_cambiar_pestana_kardex_y_bitacora(self, admin_web):
        admin_web.ir("/admin/reports")
        tab_inv = admin_web.esperar(".report-tab[data-report='inventory']")
        admin_web.clic(tab_inv)
        WebDriverWait(admin_web.d, 10).until(lambda d: "active" in tab_inv.get_attribute("class"))
        tab_bit = admin_web.esperar(".report-tab[data-report='bitacora']")
        admin_web.clic(tab_bit)
        WebDriverWait(admin_web.d, 10).until(lambda d: "active" in tab_bit.get_attribute("class"))
        assert admin_web.d.find_element(By.ID, "reportBody").is_displayed()
