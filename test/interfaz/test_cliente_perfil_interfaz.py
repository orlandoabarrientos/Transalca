import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


def _letras(n=4):
    valor = uuid.uuid4().int
    return "".join("ABCDEFGHIJKLMNOPQRSTUVWXYZ"[(valor >> (5 * i)) % 26] for i in range(n))


def _registrar_vehiculo_cliente(cliente_web, placa):
    cliente_web.ir("/client/profile")
    cliente_web.clic(cliente_web.boton("Registrar Vehículo"))
    cliente_web.esperar("#vehicleModal.show")
    cliente_web.escribir("#vMarca", "Toyota")
    cliente_web.escribir("#vModelo", "Corolla")
    cliente_web.escribir("#vAnio", "2022")
    cliente_web.escribir("#vPlaca", placa)
    cliente_web.escribir("#vColor", "Blanco")
    cliente_web.escribir("#vTipo", "Sedan")
    guardar = cliente_web.d.find_element(By.XPATH, "//div[@id='vehicleModal']//button[contains(normalize-space(.), 'Guardar')]")
    WebDriverWait(cliente_web.d, 10).until(lambda d: guardar.is_enabled())
    cliente_web.clic(guardar)
    cliente_web.esperar_toast("success")
    WebDriverWait(cliente_web.d, 15).until(lambda d: placa in d.find_element(By.ID, "vehiclesProfileBody").text)


class TestInterfazClientePerfil:
    def test_cliente_perfil_cargar_y_actualizar_datos(self, cliente_web):
        cliente_web.ir("/client/profile")
        WebDriverWait(cliente_web.d, 15).until(lambda d: d.find_element(By.ID, "fNombre").get_attribute("value") != "")
        cliente_web.escribir_telefono("#fTelefonoPrefijo", "#fTelefono", "0422", "7654321")
        cliente_web.escribir("#fDireccion", "Urbanizacion del Este Barquisimeto")
        guardar = cliente_web.d.find_element(By.CSS_SELECTOR, "#profileForm button[type=submit]")
        cliente_web.clic(guardar)
        cliente_web.esperar_toast("success")

    def test_cliente_perfil_registrar_vehiculo_y_ver_en_tabla(self, cliente_web):
        placa = f"{_letras(3)}{100 + uuid.uuid4().int % 899}"
        _registrar_vehiculo_cliente(cliente_web, placa)

    def test_cliente_perfil_editar_y_eliminar_vehiculo(self, cliente_web):
        placa = f"{_letras(3)}{100 + uuid.uuid4().int % 899}"
        _registrar_vehiculo_cliente(cliente_web, placa)
        fila = cliente_web.d.find_element(By.XPATH, f"//tbody[@id='vehiclesProfileBody']//tr[contains(., '{placa}')]")
        cliente_web.clic(fila.find_element(By.CSS_SELECTOR, "button[title='Editar']"))
        cliente_web.esperar("#vehicleModal.show")
        cliente_web.escribir("#vModelo", "Yaris")
        guardar = cliente_web.d.find_element(By.XPATH, "//div[@id='vehicleModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(cliente_web.d, 10).until(lambda d: guardar.is_enabled())
        cliente_web.clic(guardar)
        cliente_web.esperar_toast("success")
        WebDriverWait(cliente_web.d, 15).until(
            lambda d: "Yaris" in d.find_element(By.ID, "vehiclesProfileBody").text
        )
        fila2 = cliente_web.d.find_element(By.XPATH, f"//tbody[@id='vehiclesProfileBody']//tr[contains(., '{placa}')]")
        cliente_web.clic(fila2.find_element(By.CSS_SELECTOR, "button[title='Eliminar']"))
        cliente_web.clic(cliente_web.esperar(".swal2-confirm"))
        cliente_web.esperar_toast("success")

    def test_cliente_perfil_rechaza_clave_actual_incorrecta(self, cliente_web):
        cliente_web.ir("/client/profile")
        cliente_web.escribir("#fOldPass", "ClaveIncorrecta99!")
        cliente_web.escribir("#fNewPass", "NuevaClaveSegura9!")
        cliente_web.escribir("#fConfirmPass", "NuevaClaveSegura9!")
        btn = cliente_web.d.find_element(By.CSS_SELECTOR, "#passwordForm button[type=submit]")
        cliente_web.clic(btn)
        cliente_web.esperar_toast("error")
        assert "/client/profile" in cliente_web.d.current_url
