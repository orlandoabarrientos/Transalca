from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait


class TestInterfazInventario:
    def test_inventario_cargar_tabla_stock(self, admin_web):
        admin_web.ir("/admin/inventory")
        assert "Stock" in admin_web.esperar("h4").text
        WebDriverWait(admin_web.d, 15).until(lambda d: d.find_element(By.ID, "stockBody").is_displayed())

    def test_inventario_filtrar_por_buscador_y_paginacion(self, admin_web):
        admin_web.ir("/admin/inventory")
        WebDriverWait(admin_web.d, 15).until(lambda d: d.find_element(By.ID, "stockBody").is_displayed())
        Select(admin_web.esperar("#stockPerPageSelect")).select_by_value("20")
        admin_web.escribir("#searchStock", "Caucho")
        assert admin_web.d.find_element(By.ID, "searchStock").get_attribute("value") == "Caucho"

    def test_inventario_filtrar_por_sucursal(self, admin_web):
        admin_web.ir("/admin/inventory")
        WebDriverWait(admin_web.d, 15).until(
            lambda d: len(Select(d.find_element(By.ID, "filterSucursal")).options) >= 1
        )
        sel = Select(admin_web.d.find_element(By.ID, "filterSucursal"))
        if len(sel.options) > 1:
            sel.select_by_index(1)
        WebDriverWait(admin_web.d, 10).until(lambda d: d.find_element(By.ID, "stockBody").is_displayed())
