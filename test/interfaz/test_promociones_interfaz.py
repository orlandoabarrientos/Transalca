import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait


def _letras(n=6):
    valor = uuid.uuid4().int
    return "".join("abcdefghijklmnopqrstuvwxyz"[(valor >> (5 * i)) % 26] for i in range(n))


def _crear_promocion(admin_web, nombre):
    admin_web.ir("/admin/promotions")
    admin_web.boton("Registrar Promoción").click()
    admin_web.esperar("#promoModal.show")
    admin_web.escribir("#nombre", nombre)
    admin_web.escribir("#descripcion", "Promocion de prueba Selenium")
    Select(admin_web.esperar("#tipo")).select_by_value("puntos")
    admin_web.escribir("#puntos_requeridos", "50")
    admin_web.escribir("#recompensa", "Alineacion gratis")
    admin_web.d.execute_script(
        "document.getElementById('fecha_inicio').value='2026-11-01';"
        "document.getElementById('fecha_fin').value='2026-12-31';"
        "document.getElementById('fecha_inicio').dispatchEvent(new Event('change',{bubbles:true}));"
        "document.getElementById('fecha_fin').dispatchEvent(new Event('change',{bubbles:true}));"
    )
    guardar = admin_web.d.find_element(By.XPATH, "//div[@id='promoModal']//button[contains(normalize-space(.), 'Guardar')]")
    WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
    admin_web.clic(guardar)
    admin_web.esperar_toast("success")
    WebDriverWait(admin_web.d, 15).until(lambda d: nombre in d.find_element(By.ID, "promoBody").text)


class TestInterfazPromociones:
    def test_promociones_abrir_modal_y_verificar_campos(self, admin_web):
        admin_web.ir("/admin/promotions")
        assert "Gestionar Promociones" in admin_web.esperar("h4").text
        admin_web.boton("Registrar Promoción").click()
        admin_web.esperar("#promoModal.show")
        assert admin_web.esperar("#nombre").is_displayed()
        assert admin_web.esperar("#tipo").is_displayed()
        assert admin_web.esperar("#recompensa").is_displayed()

    def test_promociones_registrar_y_ver_en_tabla(self, admin_web):
        nombre = f"Promo {_letras()}".title()
        _crear_promocion(admin_web, nombre)

    def test_promociones_modificar_recompensa_y_guardar(self, admin_web):
        nombre = f"PromoMod {_letras()}".title()
        _crear_promocion(admin_web, nombre)
        fila = admin_web.d.find_element(By.XPATH, f"//tbody[@id='promoBody']//tr[contains(., '{nombre}')]")
        admin_web.clic(fila.find_element(By.CSS_SELECTOR, "button[title='Modificar Promoción']"))
        admin_web.esperar("#promoModal.show")
        admin_web.escribir("#recompensa", "Balanceo completo gratis")
        admin_web.d.execute_script("document.querySelectorAll('.toast-custom').forEach(t => t.remove());")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='promoModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
        admin_web.clic(guardar)
        admin_web.esperar_toast("success")
        WebDriverWait(admin_web.d, 15).until(
            lambda d: "Balanceo completo gratis" in d.find_element(By.ID, "promoBody").text
        )

    def test_promociones_eliminar_y_confirmar(self, admin_web):
        nombre = f"PromoDel {_letras()}".title()
        _crear_promocion(admin_web, nombre)
        fila = admin_web.d.find_element(By.XPATH, f"//tbody[@id='promoBody']//tr[contains(., '{nombre}')]")
        admin_web.clic(fila.find_element(By.CSS_SELECTOR, "button[title='Eliminar Promoción']"))
        admin_web.clic(admin_web.esperar(".swal2-confirm"))
        admin_web.esperar_toast("success")

    def test_promociones_cambiar_pestana_tarjetas_y_buscar(self, admin_web):
        admin_web.ir("/admin/promotions")
        tab = admin_web.esperar("a[href='#tabCards']")
        admin_web.clic(tab)
        buscador = admin_web.esperar("#cardsSearch")
        buscador.send_keys("Cliente")
        assert buscador.get_attribute("value") == "Cliente"

    def test_promociones_validacion_negativa_formulario(self, admin_web):
        admin_web.ir("/admin/promotions")
        admin_web.boton("Registrar Promoción").click()
        admin_web.esperar("#promoModal.show")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='promoModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 5).until(lambda d: not guardar.is_enabled())

    def test_promociones_menu_exportar_reporte(self, admin_web):
        admin_web.ir("/admin/promotions")
        admin_web.clic(admin_web.boton("Exportar Reporte"))
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".dropdown-menu.show .dropdown-item")) >= 3
        )
