import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait


def _letras(n=6):
    valor = uuid.uuid4().int
    return "".join("abcdefghijklmnopqrstuvwxyz"[(valor >> (5 * i)) % 26] for i in range(n))


def _crear_y_buscar_empresa(admin_web, rif, razon):
    admin_web.ir("/admin/companies")
    admin_web.boton("Registrar Empresa").click()
    admin_web.esperar("#companyModal.show")
    admin_web.escribir("#fRif", rif)
    admin_web.escribir("#fRazonSocial", razon)
    admin_web.escribir("#fSector", "Logistica")
    admin_web.escribir_telefono("#fTelefonoPrefijo", "#fTelefono", "0412", "1234567")
    admin_web.escribir("#fEmail", f"emp.{_letras()}@transalca.test")
    admin_web.escribir("#fDireccion", "Zona Industrial Barquisimeto")
    guardar = admin_web.d.find_element(By.XPATH, "//div[@id='companyModal']//button[contains(normalize-space(.), 'Guardar')]")
    WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
    admin_web.clic(guardar)
    admin_web.esperar_toast("success")
    admin_web.escribir("#searchInput", razon)
    WebDriverWait(admin_web.d, 15).until(lambda d: razon in d.find_element(By.ID, "companiesTableBody").text)


class TestInterfazEmpresas:
    def test_empresas_registrar_y_ver_en_tabla(self, admin_web):
        rif = str(300000000 + uuid.uuid4().int % 90000000)
        razon = f"Transporte {_letras(5)} CA".title()
        _crear_y_buscar_empresa(admin_web, rif, razon)

    def test_empresas_filtrar_y_abrir_modal(self, admin_web):
        admin_web.ir("/admin/companies")
        WebDriverWait(admin_web.d, 15).until(lambda d: d.find_element(By.ID, "companiesTableBody").is_displayed())
        Select(admin_web.esperar("#filterEstado")).select_by_value("1")
        admin_web.clic(admin_web.boton("Registrar Empresa"))
        admin_web.esperar("#companyModal.show")
        assert admin_web.esperar("#fRif").is_displayed()
        assert admin_web.esperar("#fRazonSocial").is_displayed()

    def test_empresas_modificar_sector_y_guardar(self, admin_web):
        rif = str(300000000 + uuid.uuid4().int % 90000000)
        razon = f"Distribuidora {_letras(5)} CA".title()
        _crear_y_buscar_empresa(admin_web, rif, razon)
        admin_web.clic(admin_web.esperar("#companiesTableBody button[title='Modificar Empresa']"))
        admin_web.esperar("#companyModal.show")
        admin_web.escribir("#fSector", "Carga Pesada")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='companyModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
        admin_web.clic(guardar)
        admin_web.esperar_toast("success")

    def test_empresas_ver_detalle_y_registrar_representante(self, admin_web):
        rif = str(300000000 + uuid.uuid4().int % 90000000)
        razon = f"Flota {_letras(5)} CA".title()
        ced_rep = str(18000000 + uuid.uuid4().int % 8000000)
        _crear_y_buscar_empresa(admin_web, rif, razon)
        admin_web.clic(admin_web.esperar("#companiesTableBody tr td"))
        admin_web.clic(admin_web.esperar("a[href='#tabRepresentantes']"))
        admin_web.clic(admin_web.boton("Registrar representante"))
        admin_web.esperar("#representativeModal.show")
        admin_web.escribir("#repCedulaNumero", ced_rep)
        admin_web.escribir("#repNombre", "Elena")
        admin_web.escribir("#repApellido", "Rojas")
        admin_web.escribir_telefono("#repTelefonoPrefijo", "#repTelefono", "0412", "1234567")
        admin_web.escribir("#repEmail", f"rep.{_letras()}@transalca.test")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='representativeModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
        admin_web.clic(guardar)
        admin_web.esperar_toast("success")

    def test_empresas_eliminar_y_confirmar(self, admin_web):
        rif = str(300000000 + uuid.uuid4().int % 90000000)
        razon = f"Inversiones {_letras(5)} CA".title()
        _crear_y_buscar_empresa(admin_web, rif, razon)
        admin_web.clic(admin_web.esperar("#companiesTableBody button[title='Eliminar Empresa']"))
        admin_web.clic(admin_web.esperar(".swal2-confirm"))
        admin_web.esperar_toast("success")

    def test_empresas_registrar_vehiculo_de_flota(self, admin_web):
        rif = str(300000000 + uuid.uuid4().int % 90000000)
        razon = f"FlotaVeh {_letras(5)} CA".title()
        ced_rep = str(18000000 + uuid.uuid4().int % 8000000)
        placa = f"{_letras(3).upper()}{100 + uuid.uuid4().int % 899}"
        _crear_y_buscar_empresa(admin_web, rif, razon)
        admin_web.clic(admin_web.esperar("#companiesTableBody tr td"))
        admin_web.clic(admin_web.esperar("a[href='#tabRepresentantes']"))
        admin_web.clic(admin_web.boton("Registrar representante"))
        admin_web.esperar("#representativeModal.show")
        admin_web.escribir("#repCedulaNumero", ced_rep)
        admin_web.escribir("#repNombre", "Carlos")
        admin_web.escribir("#repApellido", "Flota")
        admin_web.escribir_telefono("#repTelefonoPrefijo", "#repTelefono", "0412", "1234567")
        admin_web.escribir("#repEmail", f"repf.{_letras()}@transalca.test")
        g_rep = admin_web.d.find_element(By.XPATH, "//div[@id='representativeModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 10).until(lambda d: g_rep.is_enabled())
        admin_web.clic(g_rep)
        admin_web.esperar_toast("success")
        WebDriverWait(admin_web.d, 10).until(lambda d: not d.find_elements(By.CSS_SELECTOR, "#representativeModal.show"))
        admin_web.clic(admin_web.esperar("a[href='#tabFlota']"))
        admin_web.d.execute_script("document.querySelectorAll('.toast-custom').forEach(t => t.remove());")
        admin_web.clic(admin_web.boton("Registrar vehiculo"))
        admin_web.esperar("#fleetModal.show")
        admin_web.escribir("#vMarca", "Chevrolet")
        admin_web.escribir("#vModelo", "NHR")
        admin_web.escribir("#vAnio", "2023")
        admin_web.escribir("#vPlaca", placa)
        WebDriverWait(admin_web.d, 10).until(lambda d: len(Select(d.find_element(By.ID, "vRepresentante")).options) > 1)
        Select(admin_web.d.find_element(By.ID, "vRepresentante")).select_by_index(1)
        g_veh = admin_web.d.find_element(By.XPATH, "//div[@id='fleetModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 10).until(lambda d: g_veh.is_enabled())
        admin_web.clic(g_veh)
        admin_web.esperar_toast("success")

    def test_empresas_validacion_negativa_rif_invalido(self, admin_web):
        admin_web.ir("/admin/companies")
        admin_web.boton("Registrar Empresa").click()
        admin_web.esperar("#companyModal.show")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='companyModal']//button[contains(normalize-space(.), 'Guardar')]")
        admin_web.escribir("#fRif", "123")
        WebDriverWait(admin_web.d, 10).until(
            lambda d: "is-invalid" in d.find_element(By.ID, "fRif").get_attribute("class")
        )
        assert not guardar.is_enabled()

    def test_empresas_navegar_pestanas_detalle(self, admin_web):
        rif = str(300000000 + uuid.uuid4().int % 90000000)
        razon = f"TabsEmp {_letras(5)} CA".title()
        _crear_y_buscar_empresa(admin_web, rif, razon)
        admin_web.clic(admin_web.esperar("#companiesTableBody tr td"))
        for href in ("#tabRepresentantes", "#tabOrdenes", "#tabFlota"):
            tab = admin_web.esperar(f"a[href='{href}']")
            admin_web.clic(tab)
            WebDriverWait(admin_web.d, 10).until(lambda d, h=href: "active" in d.find_element(By.CSS_SELECTOR, f"a[href='{h}']").get_attribute("class"))

    def test_empresas_menu_exportar_reporte(self, admin_web):
        admin_web.ir("/admin/companies")
        admin_web.clic(admin_web.boton("Exportar Reporte"))
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".dropdown-menu.show .dropdown-item")) >= 3
        )
