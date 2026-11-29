import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait


def _letras(n=5):
    valor = uuid.uuid4().int
    return "".join("abcdefghijklmnopqrstuvwxyz"[(valor >> (5 * i)) % 26] for i in range(n))


def _registrar_orden_compra(admin_web, obs):
    admin_web.ir("/admin/purchase_orders")
    admin_web.boton("Registrar Compra").click()
    admin_web.esperar("#createOrderModal.show")
    WebDriverWait(admin_web.d, 15).until(lambda d: len(Select(d.find_element(By.ID, "poSupplierSelect")).options) > 1)
    Select(admin_web.d.find_element(By.ID, "poSupplierSelect")).select_by_index(1)
    WebDriverWait(admin_web.d, 15).until(lambda d: len(Select(d.find_element(By.ID, "poSucursalSelect")).options) > 1)
    Select(admin_web.d.find_element(By.ID, "poSucursalSelect")).select_by_index(1)
    admin_web.escribir("#poObservaciones", obs)
    if not admin_web.d.find_elements(By.CSS_SELECTOR, "#poItemsBody tr"):
        admin_web.boton("Añadir producto").click()
    WebDriverWait(admin_web.d, 15).until(
        lambda d: len(Select(d.find_element(By.CSS_SELECTOR, "#poItemsBody .po-product-select")).options) > 1
    )
    Select(admin_web.d.find_element(By.CSS_SELECTOR, "#poItemsBody .po-product-select")).select_by_index(1)
    qty = admin_web.d.find_element(By.CSS_SELECTOR, "#poItemsBody .po-qty-input")
    qty.clear()
    qty.send_keys("3")
    precio = admin_web.d.find_element(By.CSS_SELECTOR, "#poItemsBody .po-price-input")
    precio.clear()
    precio.send_keys("25.00")
    btn_reg = admin_web.d.find_element(By.XPATH, "//div[@id='createOrderModal']//button[contains(normalize-space(.), 'Registrar')]")
    WebDriverWait(admin_web.d, 10).until(lambda d: btn_reg.is_enabled())
    admin_web.clic(btn_reg)
    admin_web.esperar_toast("success")
    WebDriverWait(admin_web.d, 15).until(lambda d: len(d.find_elements(By.CSS_SELECTOR, "#ordersTableBody tr")) >= 1)


class TestInterfazOrdenesCompra:
    def test_ordenes_compra_cargar_tabla_y_filtrar(self, admin_web):
        admin_web.ir("/admin/purchase_orders")
        assert "Orden de Compra" in admin_web.esperar("h4").text
        WebDriverWait(admin_web.d, 15).until(lambda d: d.find_element(By.ID, "ordersTableBody").is_displayed())
        Select(admin_web.esperar("#filterEstado")).select_by_value("pendiente")
        admin_web.escribir("#searchInput", "J-")
        assert admin_web.d.find_element(By.ID, "ordersTableBody").is_displayed()

    def test_ordenes_compra_abrir_modal_registrar_y_anadir_fila(self, admin_web):
        admin_web.ir("/admin/purchase_orders")
        admin_web.boton("Registrar Compra").click()
        admin_web.esperar("#createOrderModal.show")
        assert admin_web.esperar("#poSupplierSelect").is_displayed()
        assert admin_web.esperar("#poSucursalSelect").is_displayed()
        admin_web.boton("Añadir producto").click()
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, "#poItemsBody tr")) >= 1
        )

    def test_ordenes_compra_registrar_y_ver_detalle(self, admin_web):
        obs = f"Compra Selenium {_letras()}"
        _registrar_orden_compra(admin_web, obs)
        admin_web.clic(admin_web.esperar("#ordersTableBody button[title='Ver detalle']"))
        admin_web.esperar("#detailOrderModal.show")
        assert admin_web.d.find_element(By.ID, "detailOrderContent").is_displayed()

    def test_ordenes_compra_marcar_como_comprado(self, admin_web):
        obs = f"CompraConfirm {_letras()}"
        _registrar_orden_compra(admin_web, obs)
        Select(admin_web.esperar("#filterEstado")).select_by_value("pendiente")
        admin_web.clic(admin_web.esperar("#ordersTableBody button[title='Marcar como Comprado']"))
        admin_web.clic(admin_web.esperar(".swal2-confirm"))
        admin_web.esperar_toast("success")

    def test_ordenes_compra_remover_fila_producto(self, admin_web):
        admin_web.ir("/admin/purchase_orders")
        admin_web.boton("Registrar Compra").click()
        admin_web.esperar("#createOrderModal.show")
        admin_web.boton("Añadir producto").click()
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, "#poItemsBody tr")) >= 2
        )
        antes = len(admin_web.d.find_elements(By.CSS_SELECTOR, "#poItemsBody tr"))
        btn_del = admin_web.d.find_elements(By.CSS_SELECTOR, "#poItemsBody button[onclick*='removeProductRow']")[-1]
        admin_web.clic(btn_del)
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, "#poItemsBody tr")) == antes - 1
        )

    def test_ordenes_compra_menu_exportar_reporte(self, admin_web):
        admin_web.ir("/admin/purchase_orders")
        admin_web.clic(admin_web.boton("Exportar Reporte"))
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".dropdown-menu.show .dropdown-item")) >= 3
        )
