import uuid

import pytest
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from helpers.test_data import TEST_PASSWORD, TEST_USERS

PANTALLAS = [
    ("categories", "Gestionar Categorías"),
    ("brands", "Gestionar Marcas"),
    ("products", "Gestionar Productos"),
    ("clients", "Gestionar Clientes"),
    ("companies", "Gestionar Empresas"),
    ("credit", "Gestionar Crédito"),
    ("qr", "Gestionar Códigos QR"),
    ("mechanics", "Gestionar Mecánicos"),
    ("payment_methods", "Gestionar Métodos de Pago"),
    ("purchase_orders", "Orden de Compra"),
    ("orders_sales", "Reporte Orden de Venta"),
    ("payments", "Gestionar Pagos"),
    ("promotions", "Gestionar Promociones"),
    ("suppliers", "Gestionar Proveedores"),
    ("service_mechanics", "Gestionar Servicio Mecánico"),
    ("services", "Gestionar Servicios"),
    ("sucursales", "Gestionar Sucursales"),
    ("tasas", "Gestionar Tasa de Cambio"),
    ("tickets", "Gestionar Tickets de Soporte"),
    ("users", "Gestionar Usuarios"),
    ("roles", "Gestionar Roles y Permisos"),
    ("bitacora", "Gestionar Bitácora"),
    ("backup", "Gestionar Respaldos"),
    ("reports", "Reportes"),
]


def _letras(n=6):
    valor = uuid.uuid4().int
    return "".join("abcdefghijklmnopqrstuvwxyz"[(valor >> (5 * i)) % 26] for i in range(n))


class TestInicioDeSesion:
    def test_la_pagina_de_login_muestra_el_formulario(self, web):
        web.ir("/auth/login")
        assert web.esperar("#loginEmail").is_displayed()
        assert web.esperar("#loginPassword").get_attribute("type") == "password"
        assert web.d.find_element(By.CSS_SELECTOR, "#loginForm button[type=submit]").is_enabled()

    def test_el_administrador_ingresa_y_llega_al_dashboard(self, web):
        web.login(TEST_USERS["admin"]["email"], TEST_PASSWORD)
        web.esperar_url("/admin/dashboard")
        assert "Dashboard" in web.esperar("h4").text

    def test_credenciales_invalidas_muestran_error_y_no_salen_del_login(self, web):
        web.login(TEST_USERS["admin"]["email"], "ClaveIncorrecta9!")
        web.esperar_toast("error")
        assert "/auth/login" in web.d.current_url

    def test_pagina_privada_sin_sesion_redirige_al_login(self, web):
        web.ir("/admin/users")
        web.esperar_url("/auth/login")

    def test_recuperar_contrasena_muestra_el_formulario(self, web):
        web.ir("/auth/recover")
        assert web.esperar("input[type=email]").is_displayed()


class TestRegistroDeCliente:
    def test_un_visitante_se_registra_desde_el_formulario(self, web):
        web.ir("/auth/register")
        sufijo = uuid.uuid4().hex[:8]
        web.escribir("#regNombre", "Mario")
        web.escribir("#regApellido", "Interfaz")
        web.escribir("#regCedula", str(21000000 + uuid.uuid4().int % 8000000))
        web.escribir_telefono("#regTelefonoPrefijo", "#regTelefono", "0424", "1234567")
        web.escribir("#regDireccion", "Barquisimeto, Lara")
        web.escribir("#regEmail", f"mario.{sufijo}@transalca.test")
        web.escribir("#regPassword", TEST_PASSWORD)
        web.escribir("#regConfirmPassword", TEST_PASSWORD)
        web.clic(web.d.find_element(By.CSS_SELECTOR, "#registerForm button[type=submit]"))
        web.esperar_toast("success")

    def test_el_formulario_vacio_no_se_envia(self, web):
        web.ir("/auth/register")
        web.d.execute_script("document.getElementById('registerForm').requestSubmit()")
        invalidos = web.d.find_elements(By.CSS_SELECTOR, "#registerForm :invalid, #registerForm .is-invalid")
        assert invalidos
        assert web.d.execute_script("return document.getElementById('registerForm').checkValidity()") is False
        assert "/auth/register" in web.d.current_url


class TestNavegacionDelPanel:
    @pytest.mark.parametrize("pagina,titulo", PANTALLAS, ids=[p for p, _ in PANTALLAS])
    def test_el_menu_lateral_abre_cada_modulo(self, admin_web, pagina, titulo):
        def abrir(d):
            try:
                enlace = d.find_element(By.CSS_SELECTOR, f"a[href='/admin/{pagina}']")
                d.execute_script("arguments[0].scrollIntoView({block:'center'}); arguments[0].click();", enlace)
                return True
            except StaleElementReferenceException:
                return False
        WebDriverWait(admin_web.d, 15, ignored_exceptions=(NoSuchElementException,)).until(abrir)
        admin_web.esperar_url(f"/admin/{pagina}")
        assert titulo in admin_web.esperar("h4").text


class TestModulosSoloSuperusuario:
    def test_el_administrador_no_ve_modulos_en_el_menu(self, admin_web):
        admin_web.esperar("a[href='/admin/dashboard']")
        assert not admin_web.d.find_elements(By.CSS_SELECTOR, "a[href='/admin/modulos']")

    def test_el_superusuario_ve_modulos_y_todo_lo_demas(self, superusuario_web):
        superusuario_web.esperar("a[href='/admin/modulos']")
        assert superusuario_web.d.find_elements(By.CSS_SELECTOR, "a[href='/admin/users']")
        assert superusuario_web.d.find_elements(By.CSS_SELECTOR, "a[href='/admin/dashboard']")


class TestFormularioDeCategorias:
    def test_guardar_solo_se_habilita_con_datos_validos(self, admin_web):
        admin_web.ir("/admin/categories")
        admin_web.boton("Registrar Categoría").click()
        admin_web.esperar("#categoryModal.show")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='categoryModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 5).until(lambda d: not guardar.is_enabled())
        admin_web.escribir("#nombre", "12")
        WebDriverWait(admin_web.d, 10).until(
            lambda d: "is-invalid" in d.find_element(By.ID, "nombre").get_attribute("class"))
        admin_web.escribir("#nombre", f"Valida {_letras()}".title())
        WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
        assert admin_web.d.find_element(By.ID, "categoryModal").is_displayed()

    def test_registrar_una_categoria_y_verla_en_la_tabla(self, admin_web):
        nombre = f"Selenium {_letras()}".title()
        admin_web.ir("/admin/categories")
        admin_web.boton("Registrar Categoría").click()
        admin_web.esperar("#categoryModal.show")
        admin_web.escribir("#nombre", nombre)
        admin_web.escribir("#descripcion", "Categoria creada desde la prueba de interfaz")
        admin_web.boton("Guardar").click()
        admin_web.esperar_toast("success")
        WebDriverWait(admin_web.d, 15).until(lambda d: nombre in d.find_element(By.ID, "categoryBody").text)

    def test_el_buscador_filtra_la_tabla(self, admin_web):
        admin_web.ir("/admin/categories")
        WebDriverWait(admin_web.d, 15).until(lambda d: "Cauchos" in d.find_element(By.ID, "categoryBody").text)
        buscador = admin_web.esperar("input[placeholder^='Buscar']")
        buscador.send_keys("Cauchos")
        WebDriverWait(admin_web.d, 10).until(
            lambda d: all("Cauchos" in f.text for f in d.find_elements(By.CSS_SELECTOR, "#categoryBody tr") if f.is_displayed()))


class TestPortalDelCliente:
    def test_el_catalogo_muestra_productos_con_boton_de_compra(self, cliente_web):
        cliente_web.ir("/client/catalog")
        botones = WebDriverWait(cliente_web.d, 20).until(lambda d: d.find_elements(By.CSS_SELECTOR, ".btn-add-cart"))
        assert botones

    def test_agregar_un_producto_al_carrito(self, cliente_web):
        cliente_web.ir("/client/catalog")
        boton = WebDriverWait(cliente_web.d, 20).until(lambda d: d.find_elements(By.CSS_SELECTOR, ".btn-add-cart:not([disabled])"))[0]
        cliente_web.d.execute_script("arguments[0].scrollIntoView({block:'center'}); arguments[0].click();", boton)
        cliente_web.esperar_toast("success")
        cliente_web.ir("/client/cart")
        WebDriverWait(cliente_web.d, 15).until(lambda d: "$0,00" not in d.find_element(By.ID, "total").text
                                              and "$0.00" not in d.find_element(By.ID, "total").text)

    def test_el_centro_de_ayuda_permite_abrir_un_ticket(self, cliente_web):
        cliente_web.ir("/client/help")
        assert cliente_web.esperar("#newTicketForm").is_displayed()
        assert cliente_web.esperar("#newTicketSubject").is_enabled()
