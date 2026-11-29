import uuid

import requests
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait

from helpers.test_data import TEST_PASSWORD


def _crear_ticket_prueba(live_server):
    suf = uuid.uuid4().hex[:8]
    email = f"ticket.cli.{suf}@transalca.test"
    payload = {
        "nombre": "Sofia",
        "apellido": "Soporte",
        "cedula": f"V-{20000000 + uuid.uuid4().int % 8000000}",
        "telefono": "04145551234",
        "email": email,
        "direccion": "Barquisimeto",
        "password": TEST_PASSWORD,
        "confirm_password": TEST_PASSWORD,
    }
    sess = requests.Session()
    assert sess.post(f"{live_server}/auth/do_register", json=payload, timeout=15).status_code == 200
    assert sess.post(f"{live_server}/auth/do_login", json={"email": email, "password": TEST_PASSWORD}, timeout=15).status_code == 200
    asunto = f"Consulta Selenium {suf}"
    res = sess.post(
        f"{live_server}/api/tickets/",
        json={"asunto": asunto, "prioridad": "alta", "tipo": "general", "descripcion": "Ticket creado para prueba admin"},
        timeout=15,
    )
    assert res.status_code in (200, 201), res.text
    return asunto


class TestInterfazTickets:
    def test_tickets_cargar_panel_y_filtros(self, admin_web):
        admin_web.ir("/admin/tickets")
        assert "Gestionar Tickets de Soporte" in admin_web.esperar("h4").text
        Select(admin_web.esperar("#ticketFilterStatus")).select_by_value("abierto")
        Select(admin_web.esperar("#ticketFilterPriority")).select_by_value("alta")
        admin_web.boton("Filtrar").click()
        WebDriverWait(admin_web.d, 10).until(lambda d: d.find_element(By.ID, "ticketFilterStatus").get_attribute("value") == "abierto")

    def test_tickets_actualizar_listado(self, admin_web):
        admin_web.ir("/admin/tickets")
        boton = admin_web.boton("Actualizar")
        assert boton.is_displayed() and boton.is_enabled()
        admin_web.clic(boton)
        assert "Gestionar Tickets de Soporte" in admin_web.esperar("h4").text

    def test_tickets_admin_responder_y_cambiar_estado(self, admin_web, live_server):
        asunto = _crear_ticket_prueba(live_server)
        admin_web.ir("/admin/tickets")
        item = WebDriverWait(admin_web.d, 15).until(
            lambda d: d.find_element(By.XPATH, f"//button[contains(@class,'list-group-item') and contains(., '{asunto}')]")
        )
        admin_web.clic(item)
        Select(admin_web.esperar("#adminTicketStatusSelect")).select_by_value("en_revision")
        admin_web.clic(admin_web.esperar("#adminTicketStatusBtn"))
        admin_web.esperar_toast("success")
        respuesta = "Hemos recibido tu solicitud en Selenium"
        admin_web.escribir("#adminReplyMessage", respuesta)
        admin_web.clic(admin_web.d.find_element(By.CSS_SELECTOR, "#adminReplyForm button[type=submit]"))
        WebDriverWait(admin_web.d, 15).until(lambda d: respuesta in d.find_element(By.ID, "adminTicketChat").text)
