import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait


def _letras(n=6):
    valor = uuid.uuid4().int
    return "".join("abcdefghijklmnopqrstuvwxyz"[(valor >> (5 * i)) % 26] for i in range(n))


def _crear_y_buscar_cliente(admin_web, cedula, nombre):
    admin_web.ir("/admin/clients")
    admin_web.boton("Registrar Cliente").click()
    admin_web.esperar("#clientModal.show")
    admin_web.escribir("#fCedula", cedula)
    admin_web.escribir("#fNombre", nombre)
    admin_web.escribir("#fApellido", "Prueba")
    admin_web.escribir_telefono("#fTelefonoPrefijo", "#fTelefono", "0414", "1234567")
    admin_web.escribir("#fEmail", f"cli.{_letras()}@transalca.test")
    admin_web.escribir("#fDireccion", "Barquisimeto Centro")
    guardar = admin_web.d.find_element(By.XPATH, "//div[@id='clientModal']//button[contains(normalize-space(.), 'Guardar')]")
    WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
    admin_web.clic(guardar)
    admin_web.esperar_toast("success")
    admin_web.escribir("#searchInput", cedula)
    WebDriverWait(admin_web.d, 15).until(lambda d: cedula in d.find_element(By.ID, "clientsTableBody").text)


class TestInterfazClientes:
    def test_clientes_registrar_y_ver_en_tabla(self, admin_web):
        cedula = str(20000000 + uuid.uuid4().int % 9000000)
        nombre = f"Carlos {_letras(5)}".title()
        _crear_y_buscar_cliente(admin_web, cedula, nombre)

    def test_clientes_filtrar_por_estado_y_abrir_modal(self, admin_web):
        admin_web.ir("/admin/clients")
        WebDriverWait(admin_web.d, 15).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, "#clientsTableBody tr")) > 0
        )
        Select(admin_web.esperar("#filterEstado")).select_by_value("1")
        admin_web.clic(admin_web.boton("Registrar Cliente"))
        admin_web.esperar("#clientModal.show")
        assert admin_web.esperar("#fCedula").is_displayed()
        assert admin_web.esperar("#fNombre").is_displayed()
        assert admin_web.esperar("#fTelefonoPrefijo").is_displayed()
        assert admin_web.esperar("#fTelefono").is_displayed()

    def test_clientes_modificar_datos_y_guardar(self, admin_web):
        cedula = str(20000000 + uuid.uuid4().int % 9000000)
        nombre = f"Pedro {_letras(5)}".title()
        _crear_y_buscar_cliente(admin_web, cedula, nombre)
        admin_web.clic(admin_web.esperar("#clientsTableBody button[title='Modificar Cliente']"))
        admin_web.esperar("#clientModal.show")
        admin_web.escribir("#fDireccion", "Avenida Venezuela Barquisimeto")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='clientModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
        admin_web.clic(guardar)
        admin_web.esperar_toast("success")

    def test_clientes_ver_detalle_y_registrar_vehiculo(self, admin_web):
        cedula = str(20000000 + uuid.uuid4().int % 9000000)
        nombre = f"Diego {_letras(5)}".title()
        placa = f"{_letras(3).upper()}{100 + uuid.uuid4().int % 899}"
        _crear_y_buscar_cliente(admin_web, cedula, nombre)
        admin_web.clic(admin_web.esperar("#clientsTableBody tr td"))
        admin_web.clic(admin_web.boton("Registrar Vehículo"))
        admin_web.esperar("#vehicleModal.show")
        admin_web.escribir("#vMarca", "Ford")
        admin_web.escribir("#vModelo", "Fiesta")
        admin_web.escribir("#vAnio", "2020")
        admin_web.escribir("#vPlaca", placa)
        admin_web.escribir("#vColor", "Gris")
        admin_web.escribir("#vTipo", "Sedan")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='vehicleModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
        admin_web.clic(guardar)
        admin_web.esperar_toast("success")

    def test_clientes_eliminar_y_confirmar(self, admin_web):
        cedula = str(20000000 + uuid.uuid4().int % 9000000)
        nombre = f"Mario {_letras(5)}".title()
        _crear_y_buscar_cliente(admin_web, cedula, nombre)
        admin_web.clic(admin_web.esperar("#clientsTableBody button[title='Eliminar Cliente']"))
        admin_web.clic(admin_web.esperar(".swal2-confirm"))
        admin_web.esperar_toast("success")

    def test_clientes_validacion_negativa_cedula_invalida(self, admin_web):
        admin_web.ir("/admin/clients")
        admin_web.boton("Registrar Cliente").click()
        admin_web.esperar("#clientModal.show")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='clientModal']//button[contains(normalize-space(.), 'Guardar')]")
        admin_web.escribir("#fCedula", "12")
        WebDriverWait(admin_web.d, 10).until(
            lambda d: "is-invalid" in d.find_element(By.ID, "fCedula").get_attribute("class")
        )
        assert not guardar.is_enabled()

    def test_clientes_navegar_pestanas_detalle(self, admin_web):
        cedula = str(20000000 + uuid.uuid4().int % 9000000)
        nombre = f"TabsCli {_letras(4)}".title()
        _crear_y_buscar_cliente(admin_web, cedula, nombre)
        admin_web.clic(admin_web.esperar("#clientsTableBody tr td"))
        for href in ("#tabServicios", "#tabTickets", "#tabOrdenes", "#tabNotificaciones", "#tabBitacora", "#tabVehiculos"):
            tab = admin_web.esperar(f"a[href='{href}']")
            admin_web.clic(tab)
            WebDriverWait(admin_web.d, 10).until(lambda d, h=href: "active" in d.find_element(By.CSS_SELECTOR, f"a[href='{h}']").get_attribute("class"))

    def test_clientes_menu_exportar_reporte(self, admin_web):
        admin_web.ir("/admin/clients")
        admin_web.clic(admin_web.boton("Exportar Reporte"))
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".dropdown-menu.show .dropdown-item")) >= 3
        )
