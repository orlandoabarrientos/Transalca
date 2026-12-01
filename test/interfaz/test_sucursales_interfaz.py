import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


def _letras(n=6):
    valor = uuid.uuid4().int
    return "".join("abcdefghijklmnopqrstuvwxyz"[(valor >> (5 * i)) % 26] for i in range(n))


def _crear_y_buscar_sucursal(admin_web, nombre):
    admin_web.ir("/admin/sucursales")
    admin_web.boton("Registrar Sucursal").click()
    admin_web.esperar("#sucursalModal.show")
    admin_web.escribir("#nombre", nombre)
    admin_web.escribir("#direccion", "Av Lara Este")
    admin_web.escribir_telefono("#telefono_prefijo", "#telefono", "0414", "1234567")
    admin_web.escribir("#email", f"suc.{_letras()}@transalca.test")
    guardar = admin_web.d.find_element(By.XPATH, "//div[@id='sucursalModal']//button[contains(normalize-space(.), 'Guardar')]")
    WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
    admin_web.clic(guardar)
    admin_web.esperar_toast("success")
    buscadores = admin_web.d.find_elements(By.CSS_SELECTOR, "input[placeholder^='Buscar']")
    if buscadores:
        buscadores[0].clear()
        buscadores[0].send_keys(nombre)
    WebDriverWait(admin_web.d, 15).until(lambda d: nombre in d.find_element(By.ID, "sucursalBody").text)


class TestInterfazSucursales:
    def test_sucursales_abrir_modal_y_validar_formulario(self, admin_web):
        admin_web.ir("/admin/sucursales")
        admin_web.boton("Registrar Sucursal").click()
        admin_web.esperar("#sucursalModal.show")
        assert admin_web.esperar("#nombre").is_displayed()
        assert admin_web.esperar("#direccion").is_displayed()
        assert admin_web.esperar("#telefono_prefijo").is_displayed()
        assert admin_web.esperar("#telefono").is_displayed()

    def test_sucursales_registrar_y_ver_en_tabla(self, admin_web):
        nombre = f"Sucursal {_letras()}".title()
        _crear_y_buscar_sucursal(admin_web, nombre)

    def test_sucursales_modificar_direccion_y_guardar(self, admin_web):
        nombre = f"SucMod {_letras()}".title()
        _crear_y_buscar_sucursal(admin_web, nombre)
        admin_web.ir("/admin/sucursales")
        buscadores = admin_web.d.find_elements(By.CSS_SELECTOR, "input[placeholder^='Buscar']")
        if buscadores:
            buscadores[0].send_keys(nombre)
        WebDriverWait(admin_web.d, 15).until(lambda d: nombre in d.find_element(By.ID, "sucursalBody").text)
        fila = admin_web.d.find_element(By.XPATH, f"//tbody[@id='sucursalBody']//tr[contains(., '{nombre}')]")
        admin_web.clic(fila.find_element(By.CSS_SELECTOR, "button[title='Modificar Sucursal']"))
        admin_web.esperar("#sucursalModal.show")
        WebDriverWait(admin_web.d, 10).until(
            lambda d: d.find_element(By.ID, "sucursalId").get_attribute("value") != ""
        )
        admin_web.escribir("#direccion", "Av Libertador Oeste")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='sucursalModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
        admin_web.clic(guardar)
        admin_web.esperar_toast("success")
        WebDriverWait(admin_web.d, 10).until(lambda d: not d.find_elements(By.CSS_SELECTOR, "#sucursalModal.show"))
        buscadores = admin_web.d.find_elements(By.CSS_SELECTOR, "input[placeholder^='Buscar']")
        if buscadores:
            buscadores[0].clear()
            buscadores[0].send_keys(nombre)
        WebDriverWait(admin_web.d, 15).until(
            lambda d: "Av Libertador Oeste" in d.find_element(By.ID, "sucursalBody").text
        )

    def test_sucursales_eliminar_y_confirmar(self, admin_web):
        nombre = f"SucDel {_letras()}".title()
        _crear_y_buscar_sucursal(admin_web, nombre)
        fila = admin_web.d.find_element(By.XPATH, f"//tbody[@id='sucursalBody']//tr[contains(., '{nombre}')]")
        admin_web.clic(fila.find_element(By.CSS_SELECTOR, "button[title='Eliminar Sucursal']"))
        admin_web.clic(admin_web.esperar(".swal2-confirm"))
        admin_web.esperar_toast("success")

    def test_sucursales_validacion_negativa_email_invalido(self, admin_web):
        admin_web.ir("/admin/sucursales")
        admin_web.boton("Registrar Sucursal").click()
        admin_web.esperar("#sucursalModal.show")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='sucursalModal']//button[contains(normalize-space(.), 'Guardar')]")
        admin_web.escribir("#email", "correo-sin-arroba")
        WebDriverWait(admin_web.d, 10).until(
            lambda d: "is-invalid" in d.find_element(By.ID, "email").get_attribute("class")
        )
        assert not guardar.is_enabled()

    def test_sucursales_menu_exportar_reporte(self, admin_web):
        admin_web.ir("/admin/sucursales")
        admin_web.clic(admin_web.boton("Exportar Reporte"))
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".dropdown-menu.show .dropdown-item")) >= 3
        )
