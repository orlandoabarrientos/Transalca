import os
import re
import uuid
from pathlib import Path

import pytest
import requests

from helpers.test_data import TEST_PASSWORD, TEST_USERS

webdriver = pytest.importorskip("selenium.webdriver")
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

CAPTURAS = os.getenv("CAPTURAS_INTERFAZ", "").strip()


@pytest.fixture(scope="session")
def driver():
    opciones = webdriver.ChromeOptions()
    opciones.browser_version = os.getenv("SELENIUM_CHROME_VERSION", "stable")
    default_headless = "1" if os.getenv("CI") else "0"
    headless = os.getenv("SELENIUM_HEADLESS", default_headless).strip().lower() in ("1", "true", "yes")
    args = ["--window-size=1366,768", "--disable-gpu", "--no-sandbox", "--lang=es"]
    if headless:
        args.insert(0, "--headless=new")
    for arg in args:
        opciones.add_argument(arg)
    try:
        navegador = webdriver.Chrome(options=opciones)
    except Exception as exc:
        pytest.skip(f"Chrome/ChromeDriver no disponible para Selenium: {exc}")
    navegador.set_page_load_timeout(30)
    yield navegador
    navegador.quit()


@pytest.fixture
def web(driver, live_server, request):
    driver.delete_all_cookies()
    navegador = Navegador(driver, live_server)
    yield navegador
    if CAPTURAS:
        Path(CAPTURAS).mkdir(parents=True, exist_ok=True)
        nombre = re.sub(r"[^\w.-]+", "_", request.node.name)[:90]
        try:
            driver.save_screenshot(str(Path(CAPTURAS) / f"{nombre}.png"))
        except Exception:
            pass


@pytest.fixture
def admin_web(web):
    web.login(TEST_USERS["admin"]["email"], TEST_PASSWORD)
    web.esperar_url("/admin/dashboard")
    return web


@pytest.fixture
def superusuario_web(web):
    web.login(TEST_USERS["superusuario"]["email"], TEST_PASSWORD)
    web.esperar_url("/admin/dashboard")
    return web


@pytest.fixture
def cliente_web(web, live_server):
    sufijo = uuid.uuid4().hex[:8]
    numero = str(uuid.uuid4().int)[:8]
    email = f"cliente.selenium.{sufijo}@transalca.test"
    payload = {
        "nombre": "Carla", "apellido": "Selenium", "cedula": f"V-{int(numero) % 9000000 + 20000000}",
        "telefono": "04145551234", "email": email, "direccion": "Barquisimeto",
        "password": TEST_PASSWORD, "confirm_password": TEST_PASSWORD,
    }
    respuesta = requests.post(f"{live_server}/auth/do_register", json=payload, timeout=15)
    assert respuesta.status_code == 200, respuesta.text
    web.login(email, TEST_PASSWORD)
    web.esperar_url("/client/")
    return web


class Navegador:
    def __init__(self, driver, base):
        self.d = driver
        self.base = base

    def ir(self, ruta):
        self.d.get(self.base + ruta)
        self.esperar_carga()

    def esperar_carga(self):
        WebDriverWait(self.d, 20).until(lambda d: d.execute_script("return document.readyState") == "complete")
        self.ocultar_alertas_ajenas()

    def esperar_url(self, fragmento, segundos=20):
        WebDriverWait(self.d, segundos).until(lambda d: fragmento in d.current_url)
        self.esperar_carga()

    def esperar(self, css, segundos=15):
        return WebDriverWait(self.d, segundos).until(EC.visibility_of_element_located((By.CSS_SELECTOR, css)))

    def esperar_toast(self, tipo, segundos=15):
        return WebDriverWait(self.d, segundos).until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, f".toast-custom.{tipo}")))

    def boton(self, texto, segundos=15):
        xpath = f"//button[contains(normalize-space(.), '{texto}')]"
        return WebDriverWait(self.d, segundos).until(EC.element_to_be_clickable((By.XPATH, xpath)))

    def clic(self, elemento):
        self.d.execute_script("arguments[0].scrollIntoView({block:'center'}); arguments[0].click();", elemento)

    def escribir(self, css, valor):
        campo = self.esperar(css)
        campo.clear()
        campo.send_keys(valor)
        return campo

    def escribir_telefono(self, prefijo_css, numero_css, prefijo, numero):
        from selenium.webdriver.support.ui import Select
        sel = Select(self.esperar(prefijo_css))
        opciones = [opt.get_attribute("value") for opt in sel.options]
        for valido in ("0412", "0414", "0416", "0422", "0424", "0426"):
            assert valido in opciones, f"Falta prefijo telefonico {valido} en {prefijo_css}"
        sel.select_by_value(prefijo)
        return self.escribir(numero_css, numero)

    def login(self, email, clave):
        self.ir("/auth/login")
        self.escribir("#loginEmail", email)
        self.escribir("#loginPassword", clave)
        self.d.find_element(By.CSS_SELECTOR, "#loginForm button[type=submit]").click()

    def ocultar_alertas_ajenas(self):
        self.d.execute_script(
            "document.querySelectorAll('.swal2-container').forEach(c => {"
            " if ((c.innerText||'').includes('Escaneo de Factura')) c.remove(); });")
