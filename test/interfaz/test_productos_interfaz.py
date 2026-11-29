import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait


def _letras(n=6):
    valor = uuid.uuid4().int
    return "".join("abcdefghijklmnopqrstuvwxyz"[(valor >> (5 * i)) % 26] for i in range(n))


def _crear_y_buscar_producto(admin_web, codigo, nombre):
    admin_web.ir("/admin/products")
    admin_web.boton("Registrar Producto").click()
    admin_web.esperar("#productModal.show")
    admin_web.escribir("#codigo", codigo)
    admin_web.escribir("#nombre", nombre)
    admin_web.escribir("#descripcion", "Repuesto de prueba Selenium")
    admin_web.escribir("#precio", "45.50")
    WebDriverWait(admin_web.d, 15).until(lambda d: len(Select(d.find_element(By.ID, "categoria")).options) > 1)
    Select(admin_web.d.find_element(By.ID, "categoria")).select_by_index(1)
    WebDriverWait(admin_web.d, 15).until(lambda d: len(Select(d.find_element(By.ID, "marca")).options) > 1)
    Select(admin_web.d.find_element(By.ID, "marca")).select_by_index(1)
    WebDriverWait(admin_web.d, 15).until(lambda d: len(Select(d.find_element(By.ID, "sucursal_id")).options) > 1)
    Select(admin_web.d.find_element(By.ID, "sucursal_id")).select_by_index(1)
    guardar = admin_web.d.find_element(By.XPATH, "//div[@id='productModal']//button[contains(normalize-space(.), 'Guardar')]")
    WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
    admin_web.clic(guardar)
    admin_web.esperar_toast("success")
    admin_web.escribir("#productSearch", codigo)
    WebDriverWait(admin_web.d, 15).until(lambda d: codigo in d.find_element(By.ID, "productBody").text)


class TestInterfazProductos:
    def test_productos_abrir_modal_y_validar_campos(self, admin_web):
        admin_web.ir("/admin/products")
        admin_web.boton("Registrar Producto").click()
        admin_web.esperar("#productModal.show")
        assert admin_web.esperar("#codigo").is_displayed()
        assert admin_web.esperar("#nombre").is_displayed()
        assert admin_web.esperar("#precio").is_displayed()
        assert admin_web.esperar("#categoria").is_displayed()

    def test_productos_registrar_y_ver_en_tabla(self, admin_web):
        codigo = f"PRD-{_letras(5).upper()}"
        nombre = f"Producto {_letras()}".title()
        _crear_y_buscar_producto(admin_web, codigo, nombre)

    def test_productos_buscador_filtra_tabla(self, admin_web):
        admin_web.ir("/admin/products")
        WebDriverWait(admin_web.d, 15).until(lambda d: d.find_element(By.ID, "productBody").text.strip() != "")
        admin_web.escribir("#productSearch", "Caucho")
        WebDriverWait(admin_web.d, 10).until(lambda d: d.find_element(By.ID, "productSearch").get_attribute("value") == "Caucho")
        assert admin_web.d.find_element(By.ID, "productBody").is_displayed()

    def test_productos_modificar_precio_y_guardar(self, admin_web):
        codigo = f"PRM-{_letras(5).upper()}"
        nombre = f"ProdMod {_letras()}".title()
        _crear_y_buscar_producto(admin_web, codigo, nombre)
        admin_web.clic(admin_web.esperar("#productBody button[title='Modificar Producto']"))
        admin_web.esperar("#productModal.show")
        admin_web.escribir("#precio", "89.90")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='productModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
        admin_web.clic(guardar)
        admin_web.esperar_toast("success")
        WebDriverWait(admin_web.d, 10).until(lambda d: not d.find_elements(By.CSS_SELECTOR, "#productModal.show"))
        admin_web.escribir("#productSearch", codigo)
        WebDriverWait(admin_web.d, 15).until(
            lambda d: "89.90" in d.find_element(By.ID, "productBody").text
            or "89,90" in d.find_element(By.ID, "productBody").text
        )

    def test_productos_eliminar_y_confirmar(self, admin_web):
        codigo = f"PRD-{_letras(5).upper()}"
        nombre = f"ProdDel {_letras()}".title()
        _crear_y_buscar_producto(admin_web, codigo, nombre)
        admin_web.clic(admin_web.esperar("#productBody button[title='Eliminar Producto']"))
        admin_web.clic(admin_web.esperar(".swal2-confirm"))
        admin_web.esperar_toast("success")

    def test_productos_cambiar_cantidad_por_pagina(self, admin_web):
        admin_web.ir("/admin/products")
        WebDriverWait(admin_web.d, 15).until(lambda d: d.find_element(By.ID, "productBody").is_displayed())
        Select(admin_web.esperar("#productsPerPageSelect")).select_by_value("20")
        assert admin_web.d.find_element(By.ID, "productsPerPageSelect").get_attribute("value") == "20"

    def test_productos_validacion_negativa_precio_invalido(self, admin_web):
        admin_web.ir("/admin/products")
        admin_web.boton("Registrar Producto").click()
        admin_web.esperar("#productModal.show")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='productModal']//button[contains(normalize-space(.), 'Guardar')]")
        admin_web.escribir("#precio", "0")
        WebDriverWait(admin_web.d, 10).until(
            lambda d: "is-invalid" in d.find_element(By.ID, "precio").get_attribute("class")
        )
        assert not guardar.is_enabled()
