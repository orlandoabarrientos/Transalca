import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


def _letras(n=6):
    valor = uuid.uuid4().int
    return "".join("abcdefghijklmnopqrstuvwxyz"[(valor >> (5 * i)) % 26] for i in range(n))


def _crear_categoria(admin_web, nombre):
    admin_web.ir("/admin/categories")
    admin_web.boton("Registrar Categoría").click()
    admin_web.esperar("#categoryModal.show")
    admin_web.escribir("#nombre", nombre)
    admin_web.escribir("#descripcion", "Categoria inicial Selenium")
    guardar = admin_web.d.find_element(By.XPATH, "//div[@id='categoryModal']//button[contains(normalize-space(.), 'Guardar')]")
    WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
    admin_web.clic(guardar)
    admin_web.esperar_toast("success")
    buscador = admin_web.esperar("input[placeholder^='Buscar']")
    buscador.clear()
    buscador.send_keys(nombre)
    WebDriverWait(admin_web.d, 15).until(lambda d: nombre in d.find_element(By.ID, "categoryBody").text)


class TestInterfazCategoriasCRUD:
    def test_categorias_modificar_y_guardar_cambios(self, admin_web):
        nombre = f"CatMod {_letras()}".title()
        _crear_categoria(admin_web, nombre)
        admin_web.ir("/admin/categories")
        buscador = admin_web.esperar("input[placeholder^='Buscar']")
        buscador.send_keys(nombre)
        WebDriverWait(admin_web.d, 15).until(lambda d: nombre in d.find_element(By.ID, "categoryBody").text)
        btn_edit = admin_web.esperar("#categoryBody button[title='Modificar Categoría']")
        admin_web.clic(btn_edit)
        admin_web.esperar("#categoryModal.show")
        WebDriverWait(admin_web.d, 10).until(
            lambda d: d.find_element(By.ID, "categoryOldNombre").get_attribute("value") != ""
        )
        admin_web.escribir("#descripcion", "Descripcion actualizada en Selenium")
        guardar = admin_web.d.find_element(By.XPATH, "//div[@id='categoryModal']//button[contains(normalize-space(.), 'Guardar')]")
        WebDriverWait(admin_web.d, 10).until(lambda d: guardar.is_enabled())
        admin_web.clic(guardar)
        admin_web.esperar_toast("success")
        WebDriverWait(admin_web.d, 10).until(lambda d: not d.find_elements(By.CSS_SELECTOR, "#categoryModal.show"))
        buscador = admin_web.esperar("input[placeholder^='Buscar']")
        buscador.clear()
        buscador.send_keys(nombre)
        WebDriverWait(admin_web.d, 15).until(
            lambda d: "Descripcion actualizada en Selenium" in d.find_element(By.ID, "categoryBody").text
        )

    def test_categorias_eliminar_y_confirmar(self, admin_web):
        nombre = f"CatDel {_letras()}".title()
        _crear_categoria(admin_web, nombre)
        btn_del = admin_web.esperar("#categoryBody button[title='Eliminar Categoría']")
        admin_web.clic(btn_del)
        confirmar = admin_web.esperar(".swal2-confirm")
        admin_web.clic(confirmar)
        admin_web.esperar_toast("success")

    def test_categorias_menu_exportar_reporte(self, admin_web):
        admin_web.ir("/admin/categories")
        admin_web.clic(admin_web.boton("Exportar Reporte"))
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".dropdown-menu.show .dropdown-item")) >= 3
        )
