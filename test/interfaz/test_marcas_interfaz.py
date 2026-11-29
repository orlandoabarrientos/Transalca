import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


def _letras(n=6):
    valor = uuid.uuid4().int
    return "".join("abcdefghijklmnopqrstuvwxyz"[(valor >> (5 * i)) % 26] for i in range(n))


def _crear_y_buscar_marca(admin_web, nombre):
    admin_web.ir("/admin/brands")
    admin_web.boton("Registrar Marca").click()
    admin_web.esperar("#brandModal.show")
    admin_web.escribir("#nombre", nombre)
    admin_web.escribir("#descripcion", "Marca creada desde prueba de interfaz Selenium")
    guardar = admin_web.d.find_element(By.XPATH, "//div[@id='brandModal']//button[contains(normalize-space(.), 'Guardar')]")
    WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
    admin_web.clic(guardar)
    admin_web.esperar_toast("success")
    buscador = admin_web.esperar("input[placeholder^='Buscar']")
    buscador.clear()
    buscador.send_keys(nombre)
    WebDriverWait(admin_web.d, 15).until(lambda d: nombre in d.find_element(By.ID, "brandBody").text)


class TestInterfazMarcas:
    def test_marcas_guardar_se_habilita_con_datos_validos(self, admin_web):
        admin_web.ir("/admin/brands")
        admin_web.boton("Registrar Marca").click()
        admin_web.esperar("#brandModal.show")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='brandModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 5).until(lambda d: not guardar.is_enabled())
        admin_web.escribir("#nombre", f"Marca {_letras()}".title())
        WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
        assert admin_web.d.find_element(By.ID, "brandModal").is_displayed()

    def test_marcas_registrar_y_ver_en_tabla(self, admin_web):
        nombre = f"Marca {_letras()}".title()
        _crear_y_buscar_marca(admin_web, nombre)

    def test_marcas_buscador_filtra_tabla(self, admin_web):
        admin_web.ir("/admin/brands")
        WebDriverWait(admin_web.d, 15).until(lambda d: d.find_element(By.ID, "brandBody").text.strip() != "")
        primera = admin_web.d.find_element(By.CSS_SELECTOR, "#brandBody tr td").text.strip()
        buscador = admin_web.esperar("input[placeholder^='Buscar']")
        buscador.send_keys(primera)
        WebDriverWait(admin_web.d, 10).until(
            lambda d: any(primera in f.text for f in d.find_elements(By.CSS_SELECTOR, "#brandBody tr") if f.is_displayed())
        )

    def test_marcas_modificar_y_guardar_cambios(self, admin_web):
        nombre = f"MarcaMod {_letras()}".title()
        _crear_y_buscar_marca(admin_web, nombre)
        admin_web.ir("/admin/brands")
        buscador = admin_web.esperar("input[placeholder^='Buscar']")
        buscador.send_keys(nombre)
        WebDriverWait(admin_web.d, 15).until(lambda d: nombre in d.find_element(By.ID, "brandBody").text)
        admin_web.clic(admin_web.esperar("#brandBody button[title='Modificar Marca']"))
        admin_web.esperar("#brandModal.show")
        WebDriverWait(admin_web.d, 10).until(
            lambda d: d.find_element(By.ID, "brandOldNombre").get_attribute("value") != ""
        )
        admin_web.escribir("#descripcion", "Marca editada con Selenium")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='brandModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
        admin_web.clic(guardar)
        admin_web.esperar_toast("success")
        WebDriverWait(admin_web.d, 10).until(lambda d: not d.find_elements(By.CSS_SELECTOR, "#brandModal.show"))
        buscador = admin_web.esperar("input[placeholder^='Buscar']")
        buscador.clear()
        buscador.send_keys(nombre)
        WebDriverWait(admin_web.d, 15).until(
            lambda d: "Marca editada con Selenium" in d.find_element(By.ID, "brandBody").text
        )

    def test_marcas_eliminar_y_confirmar(self, admin_web):
        nombre = f"MarcaDel {_letras()}".title()
        _crear_y_buscar_marca(admin_web, nombre)
        admin_web.clic(admin_web.esperar("#brandBody button[title='Eliminar Marca']"))
        admin_web.clic(admin_web.esperar(".swal2-confirm"))
        admin_web.esperar_toast("success")

    def test_marcas_validacion_negativa_nombre_invalido(self, admin_web):
        admin_web.ir("/admin/brands")
        admin_web.boton("Registrar Marca").click()
        admin_web.esperar("#brandModal.show")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='brandModal']//button[contains(normalize-space(.), 'Guardar')]")
        admin_web.escribir("#nombre", "A")
        WebDriverWait(admin_web.d, 10).until(
            lambda d: "is-invalid" in d.find_element(By.ID, "nombre").get_attribute("class")
        )
        assert not guardar.is_enabled()

    def test_marcas_menu_exportar_reporte(self, admin_web):
        admin_web.ir("/admin/brands")
        admin_web.clic(admin_web.boton("Exportar Reporte"))
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".dropdown-menu.show .dropdown-item")) >= 3
        )
