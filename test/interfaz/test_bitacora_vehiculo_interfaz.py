from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait


class TestInterfazBitacoraVehiculo:
    def test_bitacora_vehiculo_cargar_tablas_registros_y_predicciones(self, admin_web):
        admin_web.ir("/admin/vehicle_log")
        assert "Bitacora Vehiculo" in admin_web.esperar("h4").text
        WebDriverWait(admin_web.d, 15).until(lambda d: d.find_element(By.ID, "registrosBody").is_displayed())
        assert admin_web.d.find_element(By.ID, "prediccionesBody") is not None

    def test_bitacora_vehiculo_aplicar_filtros_predicciones(self, admin_web):
        admin_web.ir("/admin/vehicle_log")
        admin_web.escribir("#filtroVehiculo", "ABC")
        tab = admin_web.esperar("a[href='#tabPredicciones']")
        admin_web.clic(tab)
        Select(admin_web.esperar("#predEstado")).select_by_value("activa")
        Select(admin_web.esperar("#predPrioridad")).select_by_value("alta")
        assert admin_web.d.find_element(By.ID, "predPrioridad").get_attribute("value") == "alta"

    def test_bitacora_vehiculo_ejecutar_actualizacion_ciclo(self, admin_web):
        admin_web.ir("/admin/vehicle_log")
        btn = admin_web.boton("Actualizar bitacora y predicciones")
        admin_web.clic(btn)
        admin_web.esperar_toast("success")

    def test_bitacora_vehiculo_menu_exportar_reporte(self, admin_web):
        admin_web.ir("/admin/vehicle_log")
        admin_web.clic(admin_web.boton("Exportar Reporte"))
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".dropdown-menu.show .dropdown-item")) >= 3
        )
