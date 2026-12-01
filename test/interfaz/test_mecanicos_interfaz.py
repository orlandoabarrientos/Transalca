import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


def _letras(n=6):
    valor = uuid.uuid4().int
    return "".join("abcdefghijklmnopqrstuvwxyz"[(valor >> (5 * i)) % 26] for i in range(n))


def _crear_y_buscar_mecanico(admin_web, cedula, nombre):
    admin_web.ir("/admin/mechanics")
    admin_web.boton("Registrar Mecánico").click()
    admin_web.esperar("#mechanicModal.show")
    admin_web.escribir("#nombre", nombre)
    admin_web.escribir("#apellido", "Mecanico")
    admin_web.escribir("#cedula", cedula)
    admin_web.escribir_telefono("#telefono_prefijo", "#telefono", "0414", "1234567")
    admin_web.escribir("#especialidad", "Alineacion y Balanceo")
    guardar = admin_web.d.find_element(By.XPATH, "//div[@id='mechanicModal']//button[contains(normalize-space(.), 'Guardar')]")
    WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
    admin_web.clic(guardar)
    admin_web.esperar_toast("success")
    buscadores = admin_web.d.find_elements(By.CSS_SELECTOR, "input[placeholder^='Buscar']")
    if buscadores:
        buscadores[0].clear()
        buscadores[0].send_keys(cedula)
    WebDriverWait(admin_web.d, 15).until(lambda d: cedula in d.find_element(By.ID, "mechanicBody").text)


class TestInterfazMecanicos:
    def test_mecanicos_abrir_modal_y_validar_formulario(self, admin_web):
        admin_web.ir("/admin/mechanics")
        admin_web.boton("Registrar Mecánico").click()
        admin_web.esperar("#mechanicModal.show")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='mechanicModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 5).until(lambda d: not guardar.is_enabled())
        assert admin_web.esperar("#nombre").is_displayed()
        assert admin_web.esperar("#cedula").is_displayed()

    def test_mecanicos_registrar_y_ver_en_tabla(self, admin_web):
        cedula = str(15000000 + uuid.uuid4().int % 9000000)
        nombre = f"Luis {_letras(5)}".title()
        _crear_y_buscar_mecanico(admin_web, cedula, nombre)

    def test_mecanicos_modificar_especialidad_y_guardar(self, admin_web):
        cedula = str(15000000 + uuid.uuid4().int % 9000000)
        nombre = f"Jose {_letras(5)}".title()
        _crear_y_buscar_mecanico(admin_web, cedula, nombre)
        admin_web.ir("/admin/mechanics")
        buscadores = admin_web.d.find_elements(By.CSS_SELECTOR, "input[placeholder^='Buscar']")
        if buscadores:
            buscadores[0].send_keys(cedula)
        WebDriverWait(admin_web.d, 15).until(lambda d: cedula in d.find_element(By.ID, "mechanicBody").text)
        fila = admin_web.d.find_element(By.XPATH, f"//tbody[@id='mechanicBody']//tr[contains(., '{cedula}')]")
        admin_web.clic(fila.find_element(By.CSS_SELECTOR, "button[title='Modificar Mecánico']"))
        admin_web.esperar("#mechanicModal.show")
        WebDriverWait(admin_web.d, 10).until(
            lambda d: d.find_element(By.ID, "mechanicOldCedula").get_attribute("value") != ""
        )
        admin_web.escribir("#especialidad", "Tren Delantero y Frenos")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='mechanicModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
        admin_web.clic(guardar)
        admin_web.esperar_toast("success")
        WebDriverWait(admin_web.d, 10).until(lambda d: not d.find_elements(By.CSS_SELECTOR, "#mechanicModal.show"))
        buscadores = admin_web.d.find_elements(By.CSS_SELECTOR, "input[placeholder^='Buscar']")
        if buscadores:
            buscadores[0].clear()
            buscadores[0].send_keys(cedula)
        WebDriverWait(admin_web.d, 15).until(
            lambda d: "Tren Delantero y Frenos" in d.find_element(By.ID, "mechanicBody").text
        )

    def test_mecanicos_eliminar_y_confirmar(self, admin_web):
        cedula = str(15000000 + uuid.uuid4().int % 9000000)
        nombre = f"Raul {_letras(5)}".title()
        _crear_y_buscar_mecanico(admin_web, cedula, nombre)
        fila = admin_web.d.find_element(By.XPATH, f"//tbody[@id='mechanicBody']//tr[contains(., '{cedula}')]")
        admin_web.clic(fila.find_element(By.CSS_SELECTOR, "button[title='Eliminar Mecánico']"))
        admin_web.clic(admin_web.esperar(".swal2-confirm"))
        admin_web.esperar_toast("success")

    def test_mecanicos_validacion_negativa_cedula_invalida(self, admin_web):
        admin_web.ir("/admin/mechanics")
        admin_web.boton("Registrar Mecánico").click()
        admin_web.esperar("#mechanicModal.show")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='mechanicModal']//button[contains(normalize-space(.), 'Guardar')]")
        admin_web.escribir("#cedula", "12")
        WebDriverWait(admin_web.d, 10).until(
            lambda d: "is-invalid" in d.find_element(By.ID, "cedula").get_attribute("class")
        )
        assert not guardar.is_enabled()

    def test_mecanicos_menu_exportar_reporte(self, admin_web):
        admin_web.ir("/admin/mechanics")
        admin_web.clic(admin_web.boton("Exportar Reporte"))
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".dropdown-menu.show .dropdown-item")) >= 3
        )
