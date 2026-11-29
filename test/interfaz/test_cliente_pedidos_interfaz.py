from pathlib import Path

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait

from helpers.archivos import PNG_1X1


class TestInterfazClientePedidos:
    def test_cliente_pedidos_cargar_vista_y_buscador(self, cliente_web):
        cliente_web.ir("/client/my_orders")
        assert "Mis Pedidos" in cliente_web.d.page_source
        buscador = cliente_web.esperar("#orderSearch")
        buscador.send_keys("ORD")
        assert cliente_web.d.find_element(By.ID, "orderSearch").get_attribute("value") == "ORD"

    def test_cliente_pedidos_ver_detalle_de_pedido_creado(self, cliente_web, tmp_path):
        comprobante = Path(tmp_path) / "comp_order.png"
        comprobante.write_bytes(PNG_1X1)
        cliente_web.ir("/client/catalog")
        boton = WebDriverWait(cliente_web.d, 20).until(
            lambda d: d.find_elements(By.CSS_SELECTOR, ".btn-add-cart:not([disabled])")
        )[0]
        cliente_web.clic(boton)
        cliente_web.esperar_toast("success")
        cliente_web.ir("/client/cart")
        WebDriverWait(cliente_web.d, 15).until(lambda d: len(Select(d.find_element(By.ID, "metodoPago")).options) > 0)
        sel = Select(cliente_web.d.find_element(By.ID, "metodoPago"))
        if len(sel.options) > 1 and not sel.options[0].get_attribute("value"):
            sel.select_by_index(1)
        cliente_web.d.find_element(By.ID, "comprobante").send_keys(str(comprobante))
        cliente_web.clic(cliente_web.esperar("#btnCheckout"))
        cliente_web.esperar(".swal2-title", segundos=20)
        cliente_web.ir("/client/my_orders")
        btn_det = WebDriverWait(cliente_web.d, 15).until(
            lambda d: d.find_element(By.XPATH, "//button[contains(normalize-space(.), 'Ver Detalle') or contains(@onclick, 'viewDetail') or contains(@onclick, 'showDetail')]")
        )
        cliente_web.clic(btn_det)
        cliente_web.esperar("#detailModal.show")
        assert cliente_web.d.find_element(By.ID, "detailBody").text.strip() != ""
