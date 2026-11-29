from selenium.webdriver.common.by import By


class TestInterfazClientePedidos:
    def test_cliente_pedidos_cargar_vista_y_buscador(self, cliente_web):
        cliente_web.ir("/client/my_orders")
        assert "Mis Pedidos" in cliente_web.d.page_source
        buscador = cliente_web.esperar("#orderSearch")
        buscador.send_keys("ORD")
        assert cliente_web.d.find_element(By.ID, "orderSearch").get_attribute("value") == "ORD"
