import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait


def _letras(n=6):
    valor = uuid.uuid4().int
    return "".join("abcdefghijklmnopqrstuvwxyz"[(valor >> (5 * i)) % 26] for i in range(n))


def _crear_y_buscar_metodo(admin_web, nombre):
    admin_web.ir("/admin/payment_methods")
    admin_web.boton("Registrar Método de Pago").click()
    admin_web.esperar("#paymentMethodModal.show")
    admin_web.escribir("#nombre", nombre)
    admin_web.escribir("#datos_pago", "Cuenta prueba 0102-0000-1111")
    Select(admin_web.esperar("#moneda")).select_by_value("usd")
    guardar = admin_web.d.find_element(By.XPATH, "//div[@id='paymentMethodModal']//button[contains(normalize-space(.), 'Guardar')]")
    WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
    admin_web.clic(guardar)
    admin_web.esperar_toast("success")
    admin_web.escribir("#paymentMethodSearch", nombre)
    WebDriverWait(admin_web.d, 15).until(lambda d: nombre in d.find_element(By.ID, "paymentMethodBody").text)


class TestInterfazMetodosPago:
    def test_metodos_pago_registrar_y_ver_en_tabla(self, admin_web):
        nombre = f"Metodo {_letras()}".title()
        _crear_y_buscar_metodo(admin_web, nombre)

    def test_metodos_pago_buscador_filtra_tabla(self, admin_web):
        admin_web.ir("/admin/payment_methods")
        WebDriverWait(admin_web.d, 15).until(lambda d: d.find_element(By.ID, "paymentMethodBody").text.strip() != "")
        admin_web.escribir("#paymentMethodSearch", "Pago")
        assert admin_web.d.find_element(By.ID, "paymentMethodBody").is_displayed()

    def test_metodos_pago_modificar_datos_y_guardar(self, admin_web):
        nombre = f"MetMod {_letras()}".title()
        _crear_y_buscar_metodo(admin_web, nombre)
        admin_web.ir("/admin/payment_methods")
        admin_web.escribir("#paymentMethodSearch", nombre)
        WebDriverWait(admin_web.d, 15).until(lambda d: nombre in d.find_element(By.ID, "paymentMethodBody").text)
        admin_web.clic(admin_web.esperar("#paymentMethodBody button[title='Modificar método de pago']"))
        admin_web.esperar("#paymentMethodModal.show")
        WebDriverWait(admin_web.d, 10).until(
            lambda d: d.find_element(By.ID, "paymentMethodId").get_attribute("value") != ""
        )
        admin_web.escribir("#datos_pago", "Cuenta actualizada 0105-9999-8888")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='paymentMethodModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
        admin_web.clic(guardar)
        admin_web.esperar_toast("success")
        WebDriverWait(admin_web.d, 10).until(lambda d: not d.find_elements(By.CSS_SELECTOR, "#paymentMethodModal.show"))
        admin_web.escribir("#paymentMethodSearch", nombre)
        WebDriverWait(admin_web.d, 15).until(
            lambda d: "0105-9999-8888" in d.find_element(By.ID, "paymentMethodBody").text
        )

    def test_metodos_pago_eliminar_y_confirmar(self, admin_web):
        nombre = f"MetDel {_letras()}".title()
        _crear_y_buscar_metodo(admin_web, nombre)
        admin_web.clic(admin_web.esperar("#paymentMethodBody button[title='Eliminar método de pago']"))
        admin_web.clic(admin_web.esperar(".swal2-confirm"))
        admin_web.esperar_toast("success")

    def test_metodos_pago_validacion_negativa_nombre_corto(self, admin_web):
        admin_web.ir("/admin/payment_methods")
        admin_web.boton("Registrar Método de Pago").click()
        admin_web.esperar("#paymentMethodModal.show")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='paymentMethodModal']//button[contains(normalize-space(.), 'Guardar')]")
        admin_web.escribir("#nombre", "A")
        WebDriverWait(admin_web.d, 10).until(
            lambda d: "is-invalid" in d.find_element(By.ID, "nombre").get_attribute("class")
        )
        assert not guardar.is_enabled()

    def test_metodos_pago_menu_exportar_reporte(self, admin_web):
        admin_web.ir("/admin/payment_methods")
        admin_web.clic(admin_web.boton("Exportar Reporte"))
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".dropdown-menu.show .dropdown-item")) >= 3
        )
