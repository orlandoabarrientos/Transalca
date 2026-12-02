import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait


def _letras(n=6):
    valor = uuid.uuid4().int
    return "".join("abcdefghijklmnopqrstuvwxyz"[(valor >> (5 * i)) % 26] for i in range(n))


def _crear_y_buscar_servicio(admin_web, nombre):
    admin_web.ir("/admin/services")
    admin_web.boton("Registrar Servicio").click()
    admin_web.esperar("#serviceModal.show")
    admin_web.escribir("#nombre", nombre)
    Select(admin_web.esperar("#tipo")).select_by_value("alineacion")
    admin_web.escribir("#descripcion", "Servicio de alineacion Selenium")
    admin_web.escribir("#precio", "30.00")
    admin_web.escribir("#duracion_estimada", "45")
    WebDriverWait(admin_web.d, 15).until(lambda d: len(Select(d.find_element(By.ID, "sucursal_id")).options) > 0)
    Select(admin_web.d.find_element(By.ID, "sucursal_id")).select_by_index(0)
    guardar = admin_web.d.find_element(By.XPATH, "//div[@id='serviceModal']//button[contains(normalize-space(.), 'Guardar')]")
    WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
    admin_web.clic(guardar)
    admin_web.esperar_toast("success")
    buscador = admin_web.esperar("input[placeholder^='Buscar']")
    buscador.clear()
    buscador.send_keys(nombre)
    WebDriverWait(admin_web.d, 15).until(lambda d: nombre in d.find_element(By.ID, "serviceBody").text)


class TestInterfazServicios:
    def test_servicios_abrir_modal_y_validar_campos(self, admin_web):
        admin_web.ir("/admin/services")
        admin_web.boton("Registrar Servicio").click()
        admin_web.esperar("#serviceModal.show")
        assert admin_web.esperar("#nombre").is_displayed()
        assert admin_web.esperar("#tipo").is_displayed()
        assert admin_web.esperar("#precio").is_displayed()

    def test_servicios_registrar_y_ver_en_tabla(self, admin_web):
        nombre = f"Servicio {_letras()}".title()
        _crear_y_buscar_servicio(admin_web, nombre)

    def test_servicios_modificar_precio_y_guardar(self, admin_web):
        nombre = f"ServMod {_letras()}".title()
        _crear_y_buscar_servicio(admin_web, nombre)
        admin_web.clic(admin_web.esperar("#serviceBody button[title='Modificar Servicio']"))
        admin_web.esperar("#serviceModal.show")
        admin_web.escribir("#precio", "55.00")
        admin_web.d.execute_script("document.querySelectorAll('.toast-custom').forEach(t => t.remove());")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='serviceModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
        admin_web.clic(guardar)
        admin_web.esperar_toast("success")
        WebDriverWait(admin_web.d, 10).until(lambda d: not d.find_elements(By.CSS_SELECTOR, "#serviceModal.show"))
        buscador = admin_web.esperar("input[placeholder^='Buscar']")
        buscador.clear()
        buscador.send_keys(nombre)
        WebDriverWait(admin_web.d, 15).until(
            lambda d: "55.00" in d.find_element(By.ID, "serviceBody").text
            or "55,00" in d.find_element(By.ID, "serviceBody").text
        )

    def test_servicios_eliminar_y_confirmar(self, admin_web):
        nombre = f"ServDel {_letras()}".title()
        _crear_y_buscar_servicio(admin_web, nombre)
        admin_web.clic(admin_web.esperar("#serviceBody button[title='Eliminar Servicio']"))
        admin_web.clic(admin_web.esperar(".swal2-confirm"))
        admin_web.esperar_toast("success")

    def test_servicios_validacion_negativa_precio_invalido(self, admin_web):
        admin_web.ir("/admin/services")
        admin_web.boton("Registrar Servicio").click()
        admin_web.esperar("#serviceModal.show")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='serviceModal']//button[contains(normalize-space(.), 'Guardar')]")
        admin_web.escribir("#precio", "0")
        WebDriverWait(admin_web.d, 10).until(
            lambda d: "is-invalid" in d.find_element(By.ID, "precio").get_attribute("class")
        )
        assert not guardar.is_enabled()

    def test_servicios_menu_exportar_reporte(self, admin_web):
        admin_web.ir("/admin/services")
        admin_web.clic(admin_web.boton("Exportar Reporte"))
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".dropdown-menu.show .dropdown-item")) >= 3
        )
