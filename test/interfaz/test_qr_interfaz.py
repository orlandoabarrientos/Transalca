import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait


def _letras(n=6):
    valor = uuid.uuid4().int
    return "".join("abcdefghijklmnopqrstuvwxyz"[(valor >> (5 * i)) % 26] for i in range(n))


def _crear_qr(admin_web, nota):
    admin_web.ir("/admin/qr")
    admin_web.boton("Nuevo QR").click()
    admin_web.esperar("#qrModal.show")
    Select(admin_web.esperar("#tipo")).select_by_value("info")
    Select(admin_web.esperar("#utilidad_tipo")).select_by_value("validar_pago")
    admin_web.escribir("#contenido", nota)
    guardar = admin_web.d.find_element(By.XPATH, "//div[@id='qrModal']//button[contains(normalize-space(.), 'Guardar')]")
    WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
    admin_web.clic(guardar)
    admin_web.esperar_toast("success")
    WebDriverWait(admin_web.d, 15).until(lambda d: nota in d.find_element(By.ID, "qrBody").text)


class TestInterfazQR:
    def test_qr_abrir_modal_y_verificar_campos(self, admin_web):
        admin_web.ir("/admin/qr")
        assert "Gestionar Códigos QR" in admin_web.esperar("h4").text
        admin_web.boton("Nuevo QR").click()
        admin_web.esperar("#qrModal.show")
        assert admin_web.esperar("#tipo").is_displayed()
        assert admin_web.esperar("#utilidad_tipo").is_displayed()
        assert admin_web.esperar("#contenido").is_displayed()

    def test_qr_generar_codigo_y_ver_en_tabla(self, admin_web):
        nota = f"QR prueba {_letras()}"
        _crear_qr(admin_web, nota)

    def test_qr_ver_codigo_generado_en_modal(self, admin_web):
        nota = f"QR ver {_letras()}"
        _crear_qr(admin_web, nota)
        fila = admin_web.d.find_element(By.XPATH, f"//tbody[@id='qrBody']//tr[contains(., '{nota}')]")
        admin_web.clic(fila.find_element(By.CSS_SELECTOR, "button[title='Ver Codigo QR']"))
        admin_web.esperar("#viewQrModal.show")
        assert admin_web.d.find_element(By.ID, "viewQrModal").is_displayed()

    def test_qr_editar_contenido_y_eliminar(self, admin_web):
        nota = f"QR edit {_letras()}"
        nueva = f"QR actualizado {_letras()}"
        _crear_qr(admin_web, nota)
        fila = admin_web.d.find_element(By.XPATH, f"//tbody[@id='qrBody']//tr[contains(., '{nota}')]")
        admin_web.clic(fila.find_element(By.CSS_SELECTOR, "button[title='Editar']"))
        admin_web.esperar("#qrModal.show")
        admin_web.escribir("#contenido", nueva)
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='qrModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
        admin_web.clic(guardar)
        admin_web.esperar_toast("success")
        WebDriverWait(admin_web.d, 15).until(lambda d: nueva in d.find_element(By.ID, "qrBody").text)
        fila2 = admin_web.d.find_element(By.XPATH, f"//tbody[@id='qrBody']//tr[contains(., '{nueva}')]")
        admin_web.clic(fila2.find_element(By.CSS_SELECTOR, "button[title='Eliminar']"))
        admin_web.clic(admin_web.esperar(".swal2-confirm"))
        admin_web.esperar_toast("success")

    def test_qr_validacion_negativa_formulario_vacio(self, admin_web):
        admin_web.ir("/admin/qr")
        admin_web.boton("Nuevo QR").click()
        admin_web.esperar("#qrModal.show")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='qrModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 5).until(lambda d: not guardar.is_enabled())

    def test_qr_menu_exportar_reporte(self, admin_web):
        admin_web.ir("/admin/qr")
        admin_web.clic(admin_web.boton("Exportar Reporte"))
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".dropdown-menu.show .dropdown-item")) >= 3
        )
