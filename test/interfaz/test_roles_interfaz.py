import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


def _letras(n=6):
    valor = uuid.uuid4().int
    return "".join("abcdefghijklmnopqrstuvwxyz"[(valor >> (5 * i)) % 26] for i in range(n))


def _crear_y_buscar_rol(admin_web, nombre):
    admin_web.ir("/admin/roles")
    admin_web.boton("Registrar Rol").click()
    admin_web.esperar("#roleModal.show")
    admin_web.escribir("#nombre", nombre)
    admin_web.escribir("#descripcion", "Rol creado en prueba de interfaz")
    guardar = admin_web.d.find_element(By.XPATH, "//div[@id='roleModal']//button[contains(normalize-space(.), 'Guardar')]")
    WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
    admin_web.clic(guardar)
    admin_web.esperar_toast("success")
    buscadores = admin_web.d.find_elements(By.CSS_SELECTOR, "input[placeholder^='Buscar']")
    if buscadores:
        buscadores[0].clear()
        buscadores[0].send_keys(nombre)
    WebDriverWait(admin_web.d, 15).until(lambda d: nombre in d.find_element(By.ID, "roleBody").text)


class TestInterfazRoles:
    def test_roles_abrir_modal_y_cargar_matriz_permisos(self, admin_web):
        admin_web.ir("/admin/roles")
        assert "Gestionar Roles y Permisos" in admin_web.esperar("h4").text
        admin_web.boton("Registrar Rol").click()
        admin_web.esperar("#roleModal.show")
        WebDriverWait(admin_web.d, 15).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, "#permissionsBody tr")) > 0
        )

    def test_roles_registrar_y_ver_en_tabla(self, admin_web):
        nombre = f"Rol {_letras()}".title()
        _crear_y_buscar_rol(admin_web, nombre)

    def test_roles_modificar_permisos_y_guardar(self, admin_web):
        nombre = f"RolMod {_letras()}".title()
        _crear_y_buscar_rol(admin_web, nombre)
        fila = admin_web.d.find_element(By.XPATH, f"//tbody[@id='roleBody']//tr[contains(., '{nombre}')]")
        admin_web.clic(fila.find_element(By.CSS_SELECTOR, "button[title='Modificar rol']"))
        admin_web.esperar("#roleModal.show")
        admin_web.escribir("#descripcion", "Rol con permisos actualizados")
        checks = admin_web.d.find_elements(By.CSS_SELECTOR, "#permissionsBody input[type='checkbox']")
        if checks:
            admin_web.clic(checks[0])
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='roleModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
        admin_web.clic(guardar)
        admin_web.esperar_toast("success")

    def test_roles_eliminar_y_confirmar(self, admin_web):
        nombre = f"RolDel {_letras()}".title()
        _crear_y_buscar_rol(admin_web, nombre)
        fila = admin_web.d.find_element(By.XPATH, f"//tbody[@id='roleBody']//tr[contains(., '{nombre}')]")
        admin_web.clic(fila.find_element(By.CSS_SELECTOR, "button[title='Eliminar rol']"))
        admin_web.clic(admin_web.esperar(".swal2-confirm"))
        admin_web.esperar_toast("success")

    def test_roles_validacion_negativa_nombre_corto(self, admin_web):
        admin_web.ir("/admin/roles")
        admin_web.boton("Registrar Rol").click()
        admin_web.esperar("#roleModal.show")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='roleModal']//button[contains(normalize-space(.), 'Guardar')]")
        admin_web.escribir("#nombre", "A")
        WebDriverWait(admin_web.d, 10).until(
            lambda d: "is-invalid" in d.find_element(By.ID, "nombre").get_attribute("class")
        )
        assert not guardar.is_enabled()

    def test_roles_menu_exportar_reporte(self, admin_web):
        admin_web.ir("/admin/roles")
        admin_web.clic(admin_web.boton("Exportar Reporte"))
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".dropdown-menu.show .dropdown-item")) >= 3
        )
