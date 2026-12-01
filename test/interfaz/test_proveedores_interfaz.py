import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


def _letras(n=6):
    valor = uuid.uuid4().int
    return "".join("abcdefghijklmnopqrstuvwxyz"[(valor >> (5 * i)) % 26] for i in range(n))


def _crear_y_buscar_proveedor(admin_web, rif, nombre):
    admin_web.ir("/admin/suppliers")
    admin_web.boton("Registrar Proveedor").click()
    admin_web.esperar("#supplierModal.show")
    admin_web.escribir("#nombre", nombre)
    admin_web.escribir("#rif", rif)
    admin_web.escribir_telefono("#telefono_prefijo", "#telefono", "0414", "1234567")
    admin_web.escribir("#email", f"prov.{_letras()}@transalca.test")
    admin_web.escribir("#direccion", "Av Industrial Barquisimeto")
    guardar = admin_web.d.find_element(By.XPATH, "//div[@id='supplierModal']//button[contains(normalize-space(.), 'Guardar')]")
    WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
    admin_web.clic(guardar)
    admin_web.esperar_toast("success")
    buscadores = admin_web.d.find_elements(By.CSS_SELECTOR, "input[placeholder^='Buscar']")
    if buscadores:
        buscadores[0].clear()
        buscadores[0].send_keys(nombre)
    WebDriverWait(admin_web.d, 15).until(lambda d: nombre in d.find_element(By.ID, "supplierBody").text)


class TestInterfazProveedores:
    def test_proveedores_abrir_modal_y_validar_formulario(self, admin_web):
        admin_web.ir("/admin/suppliers")
        admin_web.boton("Registrar Proveedor").click()
        admin_web.esperar("#supplierModal.show")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='supplierModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 5).until(lambda d: not guardar.is_enabled())
        assert admin_web.esperar("#nombre").is_displayed()
        assert admin_web.esperar("#rif").is_displayed()

    def test_proveedores_registrar_y_ver_en_tabla(self, admin_web):
        rif = str(400000000 + uuid.uuid4().int % 90000000)
        nombre = f"Proveedor {_letras()}".title()
        _crear_y_buscar_proveedor(admin_web, rif, nombre)

    def test_proveedores_modificar_direccion_y_guardar(self, admin_web):
        rif = str(400000000 + uuid.uuid4().int % 90000000)
        nombre = f"ProvMod {_letras()}".title()
        _crear_y_buscar_proveedor(admin_web, rif, nombre)
        fila = admin_web.d.find_element(By.XPATH, f"//tbody[@id='supplierBody']//tr[contains(., '{nombre}')]")
        admin_web.clic(fila.find_element(By.CSS_SELECTOR, "button[title='Modificar Proveedor']"))
        admin_web.esperar("#supplierModal.show")
        admin_web.escribir("#direccion", "Zona Industrial II Lara")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='supplierModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
        admin_web.clic(guardar)
        admin_web.esperar_toast("success")

    def test_proveedores_eliminar_y_confirmar(self, admin_web):
        rif = str(400000000 + uuid.uuid4().int % 90000000)
        nombre = f"ProvDel {_letras()}".title()
        _crear_y_buscar_proveedor(admin_web, rif, nombre)
        fila = admin_web.d.find_element(By.XPATH, f"//tbody[@id='supplierBody']//tr[contains(., '{nombre}')]")
        admin_web.clic(fila.find_element(By.CSS_SELECTOR, "button[title='Eliminar Proveedor']"))
        admin_web.clic(admin_web.esperar(".swal2-confirm"))
        admin_web.esperar_toast("success")

    def test_proveedores_validacion_negativa_rif_invalido(self, admin_web):
        admin_web.ir("/admin/suppliers")
        admin_web.boton("Registrar Proveedor").click()
        admin_web.esperar("#supplierModal.show")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='supplierModal']//button[contains(normalize-space(.), 'Guardar')]")
        admin_web.escribir("#rif", "123")
        WebDriverWait(admin_web.d, 10).until(
            lambda d: "is-invalid" in d.find_element(By.ID, "rif").get_attribute("class")
        )
        assert not guardar.is_enabled()

    def test_proveedores_menu_exportar_reporte(self, admin_web):
        admin_web.ir("/admin/suppliers")
        admin_web.clic(admin_web.boton("Exportar Reporte"))
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".dropdown-menu.show .dropdown-item")) >= 3
        )
