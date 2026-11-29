import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


def _letras(n=5):
    valor = uuid.uuid4().int
    return "".join("abcdefghijklmnopqrstuvwxyz"[(valor >> (5 * i)) % 26] for i in range(n))


def _crear_tasa(admin_web, fecha, monto, fuente):
    admin_web.ir("/admin/tasas")
    admin_web.boton("Registrar Tasa").click()
    admin_web.esperar("#tasaModal.show")
    admin_web.d.execute_script(
        f"document.getElementById('fecha').value='{fecha}';"
        "document.getElementById('fecha').dispatchEvent(new Event('change',{bubbles:true}));"
    )
    admin_web.escribir("#monto", monto)
    admin_web.escribir("#fuente", fuente)
    guardar = admin_web.d.find_element(By.XPATH, "//div[@id='tasaModal']//button[contains(normalize-space(.), 'Guardar')]")
    WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
    admin_web.clic(guardar)
    admin_web.esperar_toast("success")
    buscadores = admin_web.d.find_elements(By.CSS_SELECTOR, "input[placeholder^='Buscar']")
    if buscadores:
        buscadores[0].clear()
        buscadores[0].send_keys(fuente)
    WebDriverWait(admin_web.d, 15).until(lambda d: fuente in d.find_element(By.ID, "tasaBody").text)


class TestInterfazTasas:
    def test_tasas_cargar_tabla_y_abrir_modal(self, admin_web):
        admin_web.ir("/admin/tasas")
        assert "Gestionar Tasa de Cambio" in admin_web.esperar("h4").text
        admin_web.boton("Registrar Tasa").click()
        admin_web.esperar("#tasaModal.show")
        assert admin_web.esperar("#fecha").is_displayed()
        assert admin_web.esperar("#monto").is_displayed()
        assert admin_web.esperar("#fuente").is_displayed()

    def test_tasas_registrar_manual_y_ver_en_tabla(self, admin_web):
        dia = 10 + (uuid.uuid4().int % 18)
        fuente = f"Manual {_letras()}"
        _crear_tasa(admin_web, f"2027-01-{dia:02d}", "62.45", fuente)

    def test_tasas_modificar_monto_y_guardar(self, admin_web):
        dia = 1 + (uuid.uuid4().int % 27)
        fuente = f"TasaMod {_letras()}"
        _crear_tasa(admin_web, f"2027-02-{dia:02d}", "63.10", fuente)
        fila = admin_web.d.find_element(By.XPATH, f"//tbody[@id='tasaBody']//tr[contains(., '{fuente}')]")
        admin_web.clic(fila.find_element(By.CSS_SELECTOR, "button[title='Modificar Tasa']"))
        admin_web.esperar("#tasaModal.show")
        admin_web.escribir("#monto", "65.80")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='tasaModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
        admin_web.clic(guardar)
        admin_web.esperar_toast("success")
        WebDriverWait(admin_web.d, 15).until(lambda d: "65.80" in d.find_element(By.ID, "tasaBody").text)

    def test_tasas_eliminar_y_confirmar(self, admin_web):
        dia = 1 + (uuid.uuid4().int % 27)
        fuente = f"TasaDel {_letras()}"
        _crear_tasa(admin_web, f"2027-03-{dia:02d}", "64.20", fuente)
        fila = admin_web.d.find_element(By.XPATH, f"//tbody[@id='tasaBody']//tr[contains(., '{fuente}')]")
        admin_web.clic(fila.find_element(By.CSS_SELECTOR, "button[title='Eliminar Tasa']"))
        admin_web.clic(admin_web.esperar(".swal2-confirm"))
        admin_web.esperar_toast("success")

    def test_tasas_validacion_negativa_monto_invalido(self, admin_web):
        admin_web.ir("/admin/tasas")
        admin_web.boton("Registrar Tasa").click()
        admin_web.esperar("#tasaModal.show")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='tasaModal']//button[contains(normalize-space(.), 'Guardar')]")
        admin_web.escribir("#monto", "0")
        WebDriverWait(admin_web.d, 10).until(
            lambda d: "is-invalid" in d.find_element(By.ID, "monto").get_attribute("class")
        )
        assert not guardar.is_enabled()

    def test_tasas_menu_exportar_reporte(self, admin_web):
        admin_web.ir("/admin/tasas")
        admin_web.clic(admin_web.boton("Exportar Reporte"))
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".dropdown-menu.show .dropdown-item")) >= 3
        )
