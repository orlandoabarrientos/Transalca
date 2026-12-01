import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait


def _letras(n=5):
    valor = uuid.uuid4().int
    return "".join("abcdefghijklmnopqrstuvwxyz"[(valor >> (5 * i)) % 26] for i in range(n))


def _asegurar_empresa_con_credito(admin_web):
    rif = str(310000000 + uuid.uuid4().int % 80000000)
    razon = f"CreditoEmp {_letras()} CA".title()
    admin_web.ir("/admin/companies")
    admin_web.boton("Registrar Empresa").click()
    admin_web.esperar("#companyModal.show")
    admin_web.escribir("#fRif", rif)
    admin_web.escribir("#fRazonSocial", razon)
    admin_web.escribir("#fSector", "Transporte")
    admin_web.escribir_telefono("#fTelefonoPrefijo", "#fTelefono", "0414", "1234567")
    admin_web.escribir("#fEmail", f"cred.{_letras()}@transalca.test")
    admin_web.escribir("#fDireccion", "Barquisimeto")
    admin_web.escribir("#fLimiteCredito", "5000")
    admin_web.escribir("#fDiasCredito", "30")
    guardar = admin_web.d.find_element(By.XPATH, "//div[@id='companyModal']//button[contains(normalize-space(.), 'Guardar')]")
    WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
    admin_web.clic(guardar)
    admin_web.esperar_toast("success")
    return razon


def _registrar_credito(admin_web, razon, monto="250.00"):
    admin_web.ir("/admin/credit")
    admin_web.boton("Registrar Crédito").click()
    admin_web.esperar("#registerCreditModal.show")
    WebDriverWait(admin_web.d, 15).until(
        lambda d: any(razon in o.text for o in Select(d.find_element(By.ID, "creditCompanySelect")).options)
    )
    sel = Select(admin_web.d.find_element(By.ID, "creditCompanySelect"))
    for opt in sel.options:
        if razon in opt.text:
            sel.select_by_visible_text(opt.text)
            break
    admin_web.escribir("#creditTotalAmount", monto)
    admin_web.d.execute_script(
        "document.getElementById('registerCreditStartDate').value='2026-11-01';"
        "document.getElementById('registerCreditEndDate').value='2026-12-30';"
        "document.getElementById('registerCreditStartDate').dispatchEvent(new Event('change',{bubbles:true}));"
        "document.getElementById('registerCreditEndDate').dispatchEvent(new Event('change',{bubbles:true}));"
    )
    guardar = admin_web.d.find_element(By.XPATH, "//div[@id='registerCreditModal']//button[contains(normalize-space(.), 'Guardar')]")
    WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
    admin_web.clic(guardar)
    admin_web.esperar_toast("success")
    admin_web.escribir("#searchInput", razon)
    WebDriverWait(admin_web.d, 15).until(lambda d: razon in d.find_element(By.ID, "creditTableBody").text)


class TestInterfazCredito:
    def test_credito_cargar_tabla_y_filtrar_por_estado(self, admin_web):
        admin_web.ir("/admin/credit")
        assert "Gestionar Crédito" in admin_web.esperar("h4").text
        WebDriverWait(admin_web.d, 15).until(lambda d: d.find_element(By.ID, "creditTableBody").is_displayed())
        Select(admin_web.esperar("#filterEstado")).select_by_value("activo")
        admin_web.escribir("#searchInput", "J-")
        assert admin_web.d.find_element(By.ID, "creditTableBody").is_displayed()

    def test_credito_abrir_modal_registrar_credito(self, admin_web):
        admin_web.ir("/admin/credit")
        admin_web.boton("Registrar Crédito").click()
        admin_web.esperar("#registerCreditModal.show")
        assert admin_web.esperar("#creditCompanySelect").is_displayed()
        assert admin_web.esperar("#creditTotalAmount").is_displayed()
        assert admin_web.esperar("#registerCreditStartDate").is_displayed()
        assert admin_web.esperar("#registerCreditEndDate").is_displayed()

    def test_credito_registrar_para_empresa_y_ver_en_tabla(self, admin_web):
        razon = _asegurar_empresa_con_credito(admin_web)
        _registrar_credito(admin_web, razon, "320.00")

    def test_credito_modificar_registrar_abono_y_anular(self, admin_web):
        razon = _asegurar_empresa_con_credito(admin_web)
        _registrar_credito(admin_web, razon, "400.00")
        admin_web.clic(admin_web.esperar("#creditTableBody button[title='Registrar abono']"))
        admin_web.esperar("#creditPaymentModal.show")
        admin_web.escribir("#creditPaymentAmount", "100.00")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='creditPaymentModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
        admin_web.clic(guardar)
        admin_web.esperar_toast("success")
        admin_web.escribir("#searchInput", razon)
        admin_web.clic(admin_web.esperar("#creditTableBody button[title='Anular crédito']"))
        admin_web.clic(admin_web.esperar(".swal2-confirm"))
        admin_web.esperar_toast("success")

    def test_credito_modificar_fechas_y_marcar_pagado(self, admin_web):
        razon = _asegurar_empresa_con_credito(admin_web)
        _registrar_credito(admin_web, razon, "280.00")
        admin_web.d.execute_script("document.querySelectorAll('.toast-custom').forEach(t => t.remove());")
        admin_web.clic(admin_web.esperar("#creditTableBody button[title='Modificar crédito']"))
        admin_web.esperar("#creditDatesModal.show")
        admin_web.escribir("#creditTotalEdit", "310.00")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='creditDatesModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
        admin_web.clic(guardar)
        admin_web.esperar_toast("success")
        WebDriverWait(admin_web.d, 10).until(lambda d: not d.find_elements(By.CSS_SELECTOR, "#creditDatesModal.show"))
        admin_web.escribir("#searchInput", razon)
        admin_web.d.execute_script("document.querySelectorAll('.toast-custom').forEach(t => t.remove());")
        admin_web.clic(admin_web.esperar("#creditTableBody button[title='Marcar como pagado']"))
        admin_web.clic(admin_web.esperar(".swal2-confirm"))
        admin_web.esperar_toast("success")

    def test_credito_validacion_negativa_monto_invalido(self, admin_web):
        admin_web.ir("/admin/credit")
        admin_web.boton("Registrar Crédito").click()
        admin_web.esperar("#registerCreditModal.show")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='registerCreditModal']//button[contains(normalize-space(.), 'Guardar')]")
        admin_web.escribir("#creditTotalAmount", "0")
        WebDriverWait(admin_web.d, 10).until(lambda d: not guardar.is_enabled())

    def test_credito_menu_exportar_reporte(self, admin_web):
        admin_web.ir("/admin/credit")
        admin_web.clic(admin_web.boton("Exportar Reporte"))
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".dropdown-menu.show .dropdown-item")) >= 3
        )
