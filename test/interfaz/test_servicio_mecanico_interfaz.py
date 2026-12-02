import uuid

import requests
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait

from helpers.test_data import TEST_PASSWORD


def _letras(n=5):
    valor = uuid.uuid4().int
    return "".join("abcdefghijklmnopqrstuvwxyz"[(valor >> (5 * i)) % 26] for i in range(n))


def _crear_cliente_con_vehiculo(live_server):
    suf = uuid.uuid4().hex[:8]
    cedula = f"V-{20000000 + uuid.uuid4().int % 8000000}"
    email = f"taller.cli.{suf}@transalca.test"
    placa = f"{_letras(3).upper()}{100 + uuid.uuid4().int % 899}"
    sess = requests.Session()
    r1 = sess.post(
        f"{live_server}/auth/do_register",
        json={
            "nombre": "Carlos",
            "apellido": "Taller",
            "cedula": cedula,
            "telefono": "04145551234",
            "email": email,
            "direccion": "Barquisimeto",
            "password": TEST_PASSWORD,
            "confirm_password": TEST_PASSWORD,
        },
        timeout=15,
    )
    assert r1.status_code == 200, r1.text
    assert sess.post(f"{live_server}/auth/do_login", json={"email": email, "password": TEST_PASSWORD}, timeout=15).status_code == 200
    r2 = sess.post(
        f"{live_server}/api/vehicles/",
        json={
            "cliente_cedula": cedula,
            "marca": "Toyota",
            "modelo": "Hilux",
            "anio": 2021,
            "placa": placa,
            "color": "Blanco",
            "tipo": "Camioneta",
        },
        timeout=15,
    )
    assert r2.status_code in (200, 201), r2.text
    return cedula, placa


def _registrar_asignacion(admin_web, live_server, obs):
    cedula, placa = _crear_cliente_con_vehiculo(live_server)
    admin_web.ir("/admin/service_mechanics")
    admin_web.boton("Registrar Servicio Mecánico").click()
    admin_web.esperar("#assignmentModal.show")
    WebDriverWait(admin_web.d, 15).until(lambda d: len(Select(d.find_element(By.ID, "servicio_id")).options) > 1)
    Select(admin_web.d.find_element(By.ID, "servicio_id")).select_by_index(1)
    mec_sel = Select(admin_web.d.find_element(By.ID, "mecanico_cedula"))
    if len(mec_sel.options) > 1:
        mec_sel.select_by_index(1)
    WebDriverWait(admin_web.d, 15).until(
        lambda d: any(cedula in o.get_attribute("value") or cedula in o.text for o in Select(d.find_element(By.ID, "cliente_cedula")).options)
    )
    Select(admin_web.d.find_element(By.ID, "cliente_cedula")).select_by_value(cedula)
    WebDriverWait(admin_web.d, 15).until(lambda d: len(Select(d.find_element(By.ID, "vehiculo_placa")).options) > 1)
    Select(admin_web.d.find_element(By.ID, "vehiculo_placa")).select_by_value(placa)
    admin_web.escribir("#porcentaje_comision", "25")
    admin_web.escribir("#observaciones", obs)
    guardar = admin_web.d.find_element(By.XPATH, "//div[@id='assignmentModal']//button[contains(normalize-space(.), 'Guardar')]")
    WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
    admin_web.clic(guardar)
    admin_web.esperar_toast("success")
    WebDriverWait(admin_web.d, 10).until(lambda d: not d.find_elements(By.CSS_SELECTOR, "#assignmentModal.show"))
    buscadores = admin_web.d.find_elements(By.CSS_SELECTOR, "input[placeholder^='Buscar']")
    if buscadores:
        buscadores[0].clear()
        buscadores[0].send_keys(obs)
    WebDriverWait(admin_web.d, 15).until(lambda d: obs in d.find_element(By.ID, "assignmentBody").text)


class TestInterfazServicioMecanico:
    def test_servicio_mecanico_cargar_tabla_asignaciones(self, admin_web):
        admin_web.ir("/admin/service_mechanics")
        assert "Gestionar Servicio Mecánico" in admin_web.esperar("h4").text
        WebDriverWait(admin_web.d, 15).until(lambda d: d.find_element(By.ID, "assignmentBody").is_displayed())

    def test_servicio_mecanico_abrir_modal_registrar(self, admin_web):
        admin_web.ir("/admin/service_mechanics")
        admin_web.boton("Registrar Servicio Mecánico").click()
        admin_web.esperar("#assignmentModal.show")
        assert admin_web.esperar("#servicio_id").is_displayed()
        assert admin_web.esperar("#mecanico_cedula").is_displayed()
        assert admin_web.esperar("#cliente_cedula").is_displayed()
        assert admin_web.esperar("#estado").is_displayed()

    def test_servicio_mecanico_registrar_y_ver_en_tabla(self, admin_web, live_server):
        obs = f"Recepcion Taller {_letras()}"
        _registrar_asignacion(admin_web, live_server, obs)

    def test_servicio_mecanico_modificar_y_eliminar(self, admin_web, live_server):
        obs = f"TallerCrud {_letras()}"
        obs_nueva = f"TallerEdit {_letras()}"
        _registrar_asignacion(admin_web, live_server, obs)
        fila = admin_web.d.find_element(By.XPATH, f"//tbody[@id='assignmentBody']//tr[contains(., '{obs}')]")
        admin_web.clic(fila.find_element(By.CSS_SELECTOR, "button[title='Modificar']"))
        admin_web.esperar("#assignmentModal.show")
        admin_web.escribir("#observaciones", obs_nueva)
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='assignmentModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
        admin_web.clic(guardar)
        admin_web.esperar_toast("success")
        WebDriverWait(admin_web.d, 10).until(lambda d: not d.find_elements(By.CSS_SELECTOR, "#assignmentModal.show"))
        buscadores = admin_web.d.find_elements(By.CSS_SELECTOR, "input[placeholder^='Buscar']")
        if buscadores:
            buscadores[0].clear()
            buscadores[0].send_keys(obs_nueva)
        WebDriverWait(admin_web.d, 15).until(lambda d: obs_nueva in d.find_element(By.ID, "assignmentBody").text)
        fila2 = admin_web.d.find_element(By.XPATH, f"//tbody[@id='assignmentBody']//tr[contains(., '{obs_nueva}')]")
        admin_web.clic(fila2.find_element(By.CSS_SELECTOR, "button[title='Eliminar']"))
        admin_web.clic(admin_web.esperar(".swal2-confirm"))
        admin_web.esperar_toast("success")

    def test_servicio_mecanico_asignar_mecanico_desde_modal(self, admin_web, live_server):
        cedula, placa = _crear_cliente_con_vehiculo(live_server)
        obs = f"SinMec {_letras()}"
        admin_web.ir("/admin/service_mechanics")
        admin_web.boton("Registrar Servicio Mecánico").click()
        admin_web.esperar("#assignmentModal.show")
        WebDriverWait(admin_web.d, 15).until(lambda d: len(Select(d.find_element(By.ID, "servicio_id")).options) > 1)
        Select(admin_web.d.find_element(By.ID, "servicio_id")).select_by_index(1)
        WebDriverWait(admin_web.d, 15).until(
            lambda d: any(cedula in o.get_attribute("value") for o in Select(d.find_element(By.ID, "cliente_cedula")).options)
        )
        Select(admin_web.d.find_element(By.ID, "cliente_cedula")).select_by_value(cedula)
        WebDriverWait(admin_web.d, 15).until(lambda d: len(Select(d.find_element(By.ID, "vehiculo_placa")).options) > 1)
        Select(admin_web.d.find_element(By.ID, "vehiculo_placa")).select_by_value(placa)
        admin_web.escribir("#observaciones", obs)
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='assignmentModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
        admin_web.clic(guardar)
        admin_web.esperar_toast("success")
        WebDriverWait(admin_web.d, 10).until(lambda d: not d.find_elements(By.CSS_SELECTOR, "#assignmentModal.show"))
        buscadores = admin_web.d.find_elements(By.CSS_SELECTOR, "input[placeholder^='Buscar']")
        if buscadores:
            buscadores[0].clear()
            buscadores[0].send_keys(obs)
        WebDriverWait(admin_web.d, 15).until(lambda d: obs in d.find_element(By.ID, "assignmentBody").text)
        fila = admin_web.d.find_element(By.XPATH, f"//tbody[@id='assignmentBody']//tr[contains(., '{obs}')]")
        admin_web.clic(fila.find_element(By.CSS_SELECTOR, "button[title='Asignar Mecánico']"))
        admin_web.esperar("#mechanicAssignModal.show")
        admin_web.d.execute_script("document.querySelectorAll('.toast-custom').forEach(t => t.remove());")
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(Select(d.find_element(By.ID, "assignment_mechanic_cedula")).options) > 1
        )
        Select(admin_web.d.find_element(By.ID, "assignment_mechanic_cedula")).select_by_index(1)
        admin_web.escribir("#assignment_mechanic_commission", "30")
        asignar = admin_web.d.find_element(By.XPATH, "//div[@id='mechanicAssignModal']//button[contains(normalize-space(.), 'Asignar')]")
        WebDriverWait(admin_web.d, 10).until(lambda d: asignar.is_enabled())
        admin_web.clic(asignar)
        resultado = WebDriverWait(admin_web.d, 15).until(
            lambda d: [e for e in d.find_elements(By.CSS_SELECTOR, ".swal2-confirm") if e.is_displayed()]
            or [e for e in d.find_elements(By.CSS_SELECTOR, ".toast-custom.success") if e.is_displayed()]
        )
        if any("swal2-confirm" in (el.get_attribute("class") or "") for el in resultado):
            admin_web.clic(resultado[0])
            admin_web.esperar_toast("success")

    def test_servicio_mecanico_cambiar_estado_desde_tabla(self, admin_web, live_server):
        obs = f"EstadoTab {_letras()}"
        _registrar_asignacion(admin_web, live_server, obs)
        admin_web.d.execute_script("document.querySelectorAll('.toast-custom').forEach(t => t.remove());")
        fila = admin_web.d.find_element(By.XPATH, f"//tbody[@id='assignmentBody']//tr[contains(., '{obs}')]")
        Select(fila.find_element(By.CSS_SELECTOR, ".sm-status-select")).select_by_value("en_proceso")
        admin_web.esperar_toast("success")

    def test_servicio_mecanico_validacion_negativa_formulario(self, admin_web):
        admin_web.ir("/admin/service_mechanics")
        admin_web.boton("Registrar Servicio Mecánico").click()
        admin_web.esperar("#assignmentModal.show")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='assignmentModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 5).until(lambda d: not guardar.is_enabled())
        admin_web.escribir("#observaciones", "<script>alert(1)</script>")
        WebDriverWait(admin_web.d, 10).until(
            lambda d: "is-invalid" in d.find_element(By.ID, "observaciones").get_attribute("class")
        )
        assert not guardar.is_enabled()

    def test_servicio_mecanico_menu_exportar_reporte(self, admin_web):
        admin_web.ir("/admin/service_mechanics")
        admin_web.clic(admin_web.boton("Exportar Reporte"))
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".dropdown-menu.show .dropdown-item")) >= 3
        )
