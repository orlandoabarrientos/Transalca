import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait


def _letras(n=6):
    valor = uuid.uuid4().int
    return "".join("abcdefghijklmnopqrstuvwxyz"[(valor >> (5 * i)) % 26] for i in range(n))


def _crear_y_buscar_modulo(superusuario_web, titulo, nombre_clave):
    superusuario_web.ir("/admin/modulos")
    superusuario_web.boton("Registrar Módulo").click()
    superusuario_web.esperar("#moduloModal.show")
    superusuario_web.escribir("#titulo", titulo)
    superusuario_web.escribir("#nombre", nombre_clave)
    superusuario_web.escribir("#descripcion", "Modulo creado en prueba Selenium")
    superusuario_web.escribir("#ruta", f"/admin/{nombre_clave}")
    superusuario_web.escribir("#icono", "bi bi-app")
    Select(superusuario_web.esperar("#grupo")).select_by_value("Sistema")
    guardar = superusuario_web.d.find_element(By.XPATH, "//div[@id='moduloModal']//button[contains(normalize-space(.), 'Guardar')]")
    WebDriverWait(superusuario_web.d, 10).until(lambda d: guardar.is_enabled())
    superusuario_web.clic(guardar)
    superusuario_web.esperar_toast("success")
    superusuario_web.escribir("#searchModulo", titulo)
    WebDriverWait(superusuario_web.d, 15).until(lambda d: titulo in d.find_element(By.ID, "moduloBody").text)


class TestInterfazModulos:
    def test_modulos_cargar_tabla_y_filtrar_por_grupo(self, superusuario_web):
        superusuario_web.ir("/admin/modulos")
        assert "Gestionar Módulos" in superusuario_web.esperar("h4").text
        WebDriverWait(superusuario_web.d, 15).until(lambda d: d.find_element(By.ID, "moduloBody").text.strip() != "")
        Select(superusuario_web.esperar("#filterGrupo")).select_by_value("Ventas")
        superusuario_web.escribir("#searchModulo", "Pagos")
        WebDriverWait(superusuario_web.d, 10).until(lambda d: d.find_element(By.ID, "moduloBody").is_displayed())

    def test_modulos_abrir_modal_registrar(self, superusuario_web):
        superusuario_web.ir("/admin/modulos")
        superusuario_web.boton("Registrar Módulo").click()
        superusuario_web.esperar("#moduloModal.show")
        assert superusuario_web.esperar("#titulo").is_displayed()
        assert superusuario_web.esperar("#nombre").is_displayed()
        assert superusuario_web.esperar("#ruta").is_displayed()
        assert superusuario_web.esperar("#grupo").is_displayed()

    def test_modulos_registrar_y_ver_en_tabla(self, superusuario_web):
        suf = _letras(6)
        _crear_y_buscar_modulo(superusuario_web, f"Modulo {suf}".title(), f"mod_{suf}")

    def test_modulos_modificar_y_eliminar(self, superusuario_web):
        suf = _letras(6)
        titulo = f"ModCrud {suf}".title()
        _crear_y_buscar_modulo(superusuario_web, titulo, f"modc_{suf}")
        superusuario_web.ir("/admin/modulos")
        superusuario_web.escribir("#searchModulo", titulo)
        WebDriverWait(superusuario_web.d, 15).until(lambda d: titulo in d.find_element(By.ID, "moduloBody").text)
        superusuario_web.clic(superusuario_web.esperar("#moduloBody button[title='Modificar Módulo']"))
        superusuario_web.esperar("#moduloModal.show")
        WebDriverWait(superusuario_web.d, 10).until(
            lambda d: d.find_element(By.ID, "moduloId").get_attribute("value") != ""
        )
        superusuario_web.escribir("#descripcion", "Descripcion modulo modificada")
        guardar = superusuario_web.d.find_element(By.XPATH, "//div[@id='moduloModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(superusuario_web.d, 10).until(lambda d: guardar.is_enabled())
        superusuario_web.clic(guardar)
        superusuario_web.esperar_toast("success")
        WebDriverWait(superusuario_web.d, 10).until(lambda d: not d.find_elements(By.CSS_SELECTOR, "#moduloModal.show"))
        superusuario_web.escribir("#searchModulo", titulo)
        WebDriverWait(superusuario_web.d, 15).until(lambda d: titulo in d.find_element(By.ID, "moduloBody").text)
        superusuario_web.clic(superusuario_web.esperar("#moduloBody button[title='Eliminar Módulo']"))
        superusuario_web.clic(superusuario_web.esperar(".swal2-confirm, #systemConfirmModal.show #systemConfirmAccept"))
        superusuario_web.esperar_toast("success")

    def test_modulos_validacion_negativa_campos_vacios(self, superusuario_web):
        superusuario_web.ir("/admin/modulos")
        superusuario_web.boton("Registrar Módulo").click()
        superusuario_web.esperar("#moduloModal.show")
        guardar = superusuario_web.d.find_element(By.XPATH, "//div[@id='moduloModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(superusuario_web.d, 5).until(lambda d: not guardar.is_enabled())
        superusuario_web.escribir("#ruta", "ruta_sin_barra")
        WebDriverWait(superusuario_web.d, 10).until(lambda d: not guardar.is_enabled())

    def test_modulos_menu_exportar_reporte(self, superusuario_web):
        superusuario_web.ir("/admin/modulos")
        superusuario_web.clic(superusuario_web.boton("Exportar Reporte"))
        WebDriverWait(superusuario_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".dropdown-menu.show .dropdown-item")) >= 3
        )
