import uuid

import requests
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from helpers.archivos import PNG_1X1
from helpers.test_data import TEST_PASSWORD


def _crear_pago_pendiente(live_server):
    suf = uuid.uuid4().hex[:8]
    email = f"pago.cli.{suf}@transalca.test"
    sess = requests.Session()
    r1 = sess.post(
        f"{live_server}/auth/do_register",
        json={
            "nombre": "Valeria",
            "apellido": "Pagos",
            "cedula": f"V-{21000000 + uuid.uuid4().int % 8000000}",
            "telefono": "04145551234",
            "email": email,
            "direccion": "Barquisimeto",
            "password": TEST_PASSWORD,
            "confirm_password": TEST_PASSWORD,
        },
        timeout=15,
    )
    assert r1.status_code == 200, r1.text
    assert sess.post(f"{live_server}/auth/do_login", json={"email": email, "password": TEST_PASSWORD}, timeout=15).status_code == 200
    prods = sess.get(f"{live_server}/api/products/active", timeout=15).json().get("data") or []
    disponible = next(p for p in prods if int(p.get("stock_actual") or p.get("stock") or 0) > 0)
    assert sess.post(
        f"{live_server}/api/orders/cart/add",
        json={"item_id": disponible["codigo"], "cantidad": 1},
        timeout=15,
    ).status_code == 200
    metodos = sess.get(f"{live_server}/api/payment-methods/active", timeout=15).json().get("data") or []
    metodo = metodos[0]["nombre"] if metodos else "Pago Movil"
    res = sess.post(
        f"{live_server}/api/orders/checkout",
        data={"metodo_pago": metodo},
        files={"comprobante": ("comp.png", PNG_1X1, "image/png")},
        timeout=15,
    )
    assert res.status_code in (200, 201), res.text


class TestInterfazPagos:
    def test_pagos_cargar_tablas_pendientes_y_historial(self, admin_web):
        admin_web.ir("/admin/payments")
        assert "Gestionar Pagos" in admin_web.esperar("h4").text
        WebDriverWait(admin_web.d, 15).until(lambda d: d.find_element(By.ID, "pendingBody").is_displayed())
        assert admin_web.d.find_element(By.ID, "allBody") is not None

    def test_pagos_muestra_boton_exportar_reporte(self, admin_web):
        admin_web.ir("/admin/payments")
        boton = admin_web.boton("Exportar Reporte")
        assert boton.is_displayed() and boton.is_enabled()

    def test_pagos_cambiar_pestana_historial_completo(self, admin_web):
        admin_web.ir("/admin/payments")
        tab = admin_web.esperar("a[href='#tabAll']")
        admin_web.clic(tab)
        WebDriverWait(admin_web.d, 10).until(lambda d: d.find_element(By.ID, "allBody").is_displayed())

    def test_pagos_revisar_comprobante_y_aprobar_pendiente(self, admin_web, live_server):
        _crear_pago_pendiente(live_server)
        admin_web.ir("/admin/payments")
        btn_rev = admin_web.esperar("#pendingBody button[onclick*='viewComp']")
        admin_web.clic(btn_rev)
        admin_web.esperar("#compModal.show")
        admin_web.clic(admin_web.boton("Aprobar"))
        admin_web.clic(admin_web.esperar(".swal2-confirm"))
        admin_web.esperar_toast("success")

    def test_pagos_rechazar_pago_pendiente_con_motivo(self, admin_web, live_server):
        _crear_pago_pendiente(live_server)
        admin_web.ir("/admin/payments")
        btn_rev = admin_web.esperar("#pendingBody button[onclick*='viewComp']")
        admin_web.clic(btn_rev)
        admin_web.esperar("#compModal.show")
        admin_web.clic(admin_web.boton("Rechazar"))
        motivo = admin_web.esperar("textarea.swal2-textarea")
        motivo.send_keys("Comprobante ilegible en prueba Selenium")
        admin_web.clic(admin_web.esperar(".swal2-confirm"))
        admin_web.esperar_toast("warning")

    def test_pagos_menu_exportar_reporte(self, admin_web):
        admin_web.ir("/admin/payments")
        admin_web.clic(admin_web.boton("Exportar Reporte"))
        WebDriverWait(admin_web.d, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".dropdown-menu.show .dropdown-item")) >= 3
        )
