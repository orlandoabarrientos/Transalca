from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


class TestInterfazOrdenesVenta:
    def test_ordenes_venta_cargar_reporte_y_buscador(self, admin_web):
        admin_web.ir("/admin/orders_sales")
        assert "Reporte Orden de Venta" in admin_web.esperar("h4").text
        WebDriverWait(admin_web.d, 15).until(lambda d: d.find_element(By.ID, "salesOrderBody").is_displayed())
        admin_web.escribir("#salesOrderSearch", "0001")
        assert admin_web.d.find_element(By.ID, "salesOrderSearch").get_attribute("value") == "0001"

    def test_ordenes_venta_muestra_boton_exportar_reporte(self, admin_web):
        admin_web.ir("/admin/orders_sales")
        boton = admin_web.boton("Exportar Reporte")
        assert boton.is_displayed() and boton.is_enabled()

    def test_ordenes_venta_desplegar_menu_exportacion(self, admin_web):
        admin_web.ir("/admin/orders_sales")
        admin_web.clic(admin_web.boton("Exportar Reporte"))
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".dropdown-menu.show .dropdown-item")) >= 1
        )
