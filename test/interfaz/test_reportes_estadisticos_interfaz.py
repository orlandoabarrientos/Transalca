from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait


class TestInterfazReportesEstadisticos:
    def test_estadisticos_cargar_vista_y_graficas(self, admin_web):
        admin_web.ir("/admin/report_stats")
        assert "Reportes Estadísticos" in admin_web.esperar("h4").text
        WebDriverWait(admin_web.d, 15).until(lambda d: len(d.find_elements(By.TAG_NAME, "canvas")) >= 1)

    def test_estadisticos_cambiar_filtro_temporal_y_actualizar(self, admin_web):
        admin_web.ir("/admin/report_stats")
        Select(admin_web.esperar("#timelineFilter")).select_by_value("90")
        admin_web.boton("Actualizar").click()
        WebDriverWait(admin_web.d, 10).until(lambda d: d.find_element(By.ID, "timelineFilter").get_attribute("value") == "90")
