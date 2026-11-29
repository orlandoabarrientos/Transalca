import uuid
from pathlib import Path

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait

from helpers.archivos import PNG_1X1


class TestInterfazClienteFlujos:
    def test_cliente_catalogo_filtrar_y_limpiar(self, cliente_web):
        cliente_web.ir("/client/catalog")
        cliente_web.escribir("#searchInput", "Caucho")
        WebDriverWait(cliente_web.d, 10).until(
            lambda d: d.find_element(By.ID, "searchInput").get_attribute("value") == "Caucho"
        )
        cliente_web.clic(cliente_web.boton("Limpiar"))
        WebDriverWait(cliente_web.d, 10).until(
            lambda d: d.find_element(By.ID, "searchInput").get_attribute("value") == ""
        )

    def test_cliente_carrito_modificar_cantidad_y_quitar_item(self, cliente_web):
        cliente_web.ir("/client/catalog")
        boton = WebDriverWait(cliente_web.d, 20).until(
            lambda d: d.find_elements(By.CSS_SELECTOR, ".btn-add-cart:not([disabled])")
        )[0]
        cliente_web.clic(boton)
        cliente_web.esperar_toast("success")
        cliente_web.ir("/client/cart")
        WebDriverWait(cliente_web.d, 15).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, "#cartItems button[onclick*='updateQty']")) >= 1
        )
        btns_qty = cliente_web.d.find_elements(By.CSS_SELECTOR, "#cartItems button[onclick*='updateQty']")
        total_antes = cliente_web.d.find_element(By.ID, "total").text
        cliente_web.clic(btns_qty[-1])
        WebDriverWait(cliente_web.d, 15).until(lambda d: d.find_element(By.ID, "total").text != total_antes)
        WebDriverWait(cliente_web.d, 15).until(
            lambda d: d.execute_script(
                "const b = document.querySelector(\"#cartItems button[onclick*='removeItem']\");"
                "if (b) { b.click(); return true; } return false;"
            )
        )
        WebDriverWait(cliente_web.d, 15).until(
            lambda d: "$0,00" in d.find_element(By.ID, "total").text or "$0.00" in d.find_element(By.ID, "total").text
        )

    def test_cliente_ayuda_enviar_ticket_y_ver_en_lista(self, cliente_web):
        asunto = f"Soporte UI {uuid.uuid4().hex[:6]}"
        cliente_web.ir("/client/help")
        cliente_web.escribir("#newTicketSubject", asunto)
        Select(cliente_web.esperar("#newTicketPriority")).select_by_value("media")
        cliente_web.escribir("#newTicketDescription", "Necesito asistencia con mi pedido desde Selenium")
        cliente_web.clic(cliente_web.boton("Enviar a Soporte"))
        cliente_web.esperar_toast("success")
        WebDriverWait(cliente_web.d, 15).until(
            lambda d: asunto in d.find_element(By.ID, "helpTicketsList").text
        )

    def test_cliente_carrito_finalizar_compra_con_comprobante(self, cliente_web, tmp_path):
        comprobante = Path(tmp_path) / "comprobante_ui.png"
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
        btn = cliente_web.esperar("#btnCheckout")
        WebDriverWait(cliente_web.d, 10).until(lambda d: btn.is_enabled())
        cliente_web.clic(btn)
        titulo = cliente_web.esperar(".swal2-title", segundos=20)
        assert "Pedido" in titulo.text or "realizado" in titulo.text.lower()

    def test_cliente_ayuda_desplegar_preguntas_frecuentes(self, cliente_web):
        cliente_web.ir("/client/help")
        faq = cliente_web.boton("Puedo editar mis datos personales?")
        cliente_web.clic(faq)
        assert faq.is_displayed()

    def test_cliente_ayuda_responder_en_ticket_creado(self, cliente_web):
        asunto = f"Resp UI {uuid.uuid4().hex[:6]}"
        cliente_web.ir("/client/help")
        cliente_web.escribir("#newTicketSubject", asunto)
        Select(cliente_web.esperar("#newTicketPriority")).select_by_value("alta")
        cliente_web.escribir("#newTicketDescription", "Consulta inicial desde Selenium")
        cliente_web.clic(cliente_web.boton("Enviar a Soporte"))
        cliente_web.esperar_toast("success")
        WebDriverWait(cliente_web.d, 15).until(
            lambda d: asunto in d.find_element(By.ID, "helpTicketsList").text
        )
        msg = "Seguimiento enviado por el cliente"
        cliente_web.escribir("#replyMessage", msg)
        cliente_web.clic(cliente_web.esperar("#replyBtn"))
        WebDriverWait(cliente_web.d, 15).until(
            lambda d: msg in d.find_element(By.ID, "helpChatMessages").text
        )
