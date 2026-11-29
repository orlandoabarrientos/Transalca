import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait


def _letras(n=6):
    valor = uuid.uuid4().int
    return "".join("abcdefghijklmnopqrstuvwxyz"[(valor >> (5 * i)) % 26] for i in range(n))


def _crear_y_buscar_modulo(admin_web, titulo, nombre_clave):
    admin_web.ir("/admin/modulos")
    admin_web.boton("Registrar Módulo").click()
    admin_web.esperar("#moduloModal.show")
    admin_web.escribir("#titulo", titulo)
    admin_web.escribir("#nombre", nombre_clave)
    admin_web.escribir("#descripcion", "Modulo creado en prueba Selenium")
    admin_web.escribir("#ruta", f"/admin/{nombre_clave}")
    admin_web.escribir("#icono", "bi bi-app")
    Select(admin_web.esperar("#grupo")).select_by_value("Sistema")
    guardar = admin_web.d.find_element(By.XPATH, "//div[@id='moduloModal']//button[contains(normalize-space(.), 'Guardar')]")
    WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
    admin_web.clic(guardar)
    admin_web.esperar_toast("success")
    admin_web.escribir("#searchModulo", titulo)
    WebDriverWait(admin_web.d, 15).until(lambda d: titulo in d.find_element(By.ID, "moduloBody").text)


class TestInterfazModulos:
    def test_modulos_cargar_tabla_y_filtrar_por_grupo(self, admin_web):
        admin_web.ir("/admin/modulos")
        assert "Gestionar Módulos" in admin_web.esperar("h4").text
        WebDriverWait(admin_web.d, 15).until(lambda d: d.find_element(By.ID, "moduloBody").text.strip() != "")
        Select(admin_web.esperar("#filterGrupo")).select_by_value("Ventas")
        admin_web.escribir("#searchModulo", "Pagos")
        WebDriverWait(admin_web.d, 10).until(lambda d: d.find_element(By.ID, "moduloBody").is_displayed())

    def test_modulos_abrir_modal_registrar(self, admin_web):
        admin_web.ir("/admin/modulos")
        admin_web.boton("Registrar Módulo").click()
        admin_web.esperar("#moduloModal.show")
        assert admin_web.esperar("#titulo").is_displayed()
        assert admin_web.esperar("#nombre").is_displayed()
        assert admin_web.esperar("#ruta").is_displayed()
        assert admin_web.esperar("#grupo").is_displayed()

    def test_modulos_registrar_y_ver_en_tabla(self, admin_web):
        suf = _letras(6)
        _crear_y_buscar_modulo(admin_web, f"Modulo {suf}".title(), f"mod_{suf}")

    def test_modulos_modificar_y_eliminar(self, admin_web):
        suf = _letras(6)
        titulo = f"ModCrud {suf}".title()
        _crear_y_buscar_modulo(admin_web, titulo, f"modc_{suf}")
        admin_web.ir("/admin/modulos")
        admin_web.escribir("#searchModulo", titulo)
        WebDriverWait(admin_web.d, 15).until(lambda d: titulo in d.find_element(By.ID, "moduloBody").text)
        admin_web.clic(admin_web.esperar("#moduloBody button[title='Modificar Módulo']"))
        admin_web.esperar("#moduloModal.show")
        WebDriverWait(admin_web.d, 10).until(
            lambda d: d.find_element(By.ID, "moduloId").get_attribute("value") != ""
        )
        admin_web.escribir("#descripcion", "Descripcion modulo modificada")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='moduloModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
        admin_web.clic(guardar)
        admin_web.esperar_toast("success")
        WebDriverWait(admin_web.d, 10).until(lambda d: not d.find_elements(By.CSS_SELECTOR, "#moduloModal.show"))
        admin_web.escribir("#searchModulo", titulo)
        WebDriverWait(admin_web.d, 15).until(lambda d: titulo in d.find_element(By.ID, "moduloBody").text)
        admin_web.clic(admin_web.esperar("#moduloBody button[title='Eliminar Módulo']"))
        admin_web.clic(admin_web.esperar(".swal2-confirm"))
        admin_web.esperar_toast("success")

    def test_modulos_validacion_negativa_campos_vacios(self, admin_web):
        admin_web.ir("/admin/modulos")
        admin_web.boton("Registrar Módulo").click()
        admin_web.esperar("#moduloModal.show")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='moduloModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 5).until(lambda d: not guardar.is_enabled())
        admin_web.escribir("#ruta", "ruta_sin_barra")
        WebDriverWait(admin_web.d, 10).until(lambda d: not guardar.is_enabled())

    def test_modulos_menu_exportar_reporte(self, admin_web):
        admin_web.ir("/admin/modulos")
        admin_web.clic(admin_web.boton("Exportar Reporte"))
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".dropdown-menu.show .dropdown-item")) >= 3
        )
