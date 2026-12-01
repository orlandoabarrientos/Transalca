import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait

from helpers.test_data import TEST_PASSWORD


def _letras(n=6):
    valor = uuid.uuid4().int
    return "".join("abcdefghijklmnopqrstuvwxyz"[(valor >> (5 * i)) % 26] for i in range(n))


def _crear_y_buscar_empleado(admin_web, cedula, nombre):
    admin_web.ir("/admin/users")
    admin_web.boton("Registrar Usuario").click()
    admin_web.esperar("#userModal.show")
    admin_web.escribir("#nombre", nombre)
    admin_web.escribir("#apellido", "Selenium")
    admin_web.escribir("#cedula", cedula)
    admin_web.escribir("#email", f"usr.{_letras()}@transalca.test")
    admin_web.escribir_telefono("#telefono_prefijo", "#telefono", "0414", "1234567")
    Select(admin_web.esperar("#tipo")).select_by_value("empleado")
    admin_web.escribir("#direccion", "Barquisimeto")
    WebDriverWait(admin_web.d, 15).until(lambda d: len(Select(d.find_element(By.ID, "rol_id")).options) > 1)
    Select(admin_web.d.find_element(By.ID, "rol_id")).select_by_index(1)
    admin_web.escribir("#password", TEST_PASSWORD)
    admin_web.escribir("#confirm_password", TEST_PASSWORD)
    guardar = admin_web.d.find_element(By.XPATH, "//div[@id='userModal']//button[contains(normalize-space(.), 'Guardar')]")
    WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
    admin_web.clic(guardar)
    admin_web.esperar_toast("success")
    buscadores = admin_web.d.find_elements(By.CSS_SELECTOR, "input[placeholder^='Buscar']")
    if buscadores:
        buscadores[0].clear()
        buscadores[0].send_keys(nombre)
    WebDriverWait(admin_web.d, 15).until(lambda d: nombre in d.find_element(By.ID, "userBody").text)


class TestInterfazUsuarios:
    def test_usuarios_filtrar_por_tipo(self, admin_web):
        admin_web.ir("/admin/users")
        assert "Gestionar Usuarios" in admin_web.esperar("h4").text
        WebDriverWait(admin_web.d, 15).until(lambda d: d.find_element(By.ID, "userBody").text.strip() != "")
        Select(admin_web.esperar("#filterTipo")).select_by_value("empleado")
        WebDriverWait(admin_web.d, 10).until(lambda d: d.find_element(By.ID, "userBody").text.strip() != "")

    def test_usuarios_registrar_empleado_y_ver_en_tabla(self, admin_web):
        cedula = str(22000000 + uuid.uuid4().int % 7000000)
        nombre = f"Ana {_letras(5)}".title()
        _crear_y_buscar_empleado(admin_web, cedula, nombre)

    def test_usuarios_modificar_direccion_y_guardar(self, admin_web):
        cedula = str(22000000 + uuid.uuid4().int % 7000000)
        nombre = f"Luis {_letras(5)}".title()
        _crear_y_buscar_empleado(admin_web, cedula, nombre)
        fila = admin_web.d.find_element(By.XPATH, f"//tbody[@id='userBody']//tr[contains(., '{nombre}')]")
        admin_web.clic(fila.find_element(By.CSS_SELECTOR, "button[title='Modificar Usuario']"))
        admin_web.esperar("#userModal.show")
        admin_web.escribir("#direccion", "Cabudare Estado Lara")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='userModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
        admin_web.clic(guardar)
        admin_web.esperar_toast("success")

    def test_usuarios_eliminar_y_confirmar(self, admin_web):
        cedula = str(22000000 + uuid.uuid4().int % 7000000)
        nombre = f"Sara {_letras(5)}".title()
        _crear_y_buscar_empleado(admin_web, cedula, nombre)
        fila = admin_web.d.find_element(By.XPATH, f"//tbody[@id='userBody']//tr[contains(., '{nombre}')]")
        admin_web.clic(fila.find_element(By.CSS_SELECTOR, "button[title='Eliminar Usuario']"))
        admin_web.clic(admin_web.esperar(".swal2-confirm"))
        admin_web.esperar_toast("success")

    def test_usuarios_validacion_negativa_claves_no_coinciden(self, admin_web):
        admin_web.ir("/admin/users")
        admin_web.boton("Registrar Usuario").click()
        admin_web.esperar("#userModal.show")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='userModal']//button[contains(normalize-space(.), 'Guardar')]")
        admin_web.escribir("#password", TEST_PASSWORD)
        admin_web.escribir("#confirm_password", "OtraClaveDistinta9!")
        WebDriverWait(admin_web.d, 10).until(
            lambda d: "is-invalid" in d.find_element(By.ID, "confirm_password").get_attribute("class")
        )
        assert not guardar.is_enabled()

    def test_usuarios_menu_exportar_reporte(self, admin_web):
        admin_web.ir("/admin/users")
        admin_web.clic(admin_web.boton("Exportar Reporte"))
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".dropdown-menu.show .dropdown-item")) >= 3
        )
