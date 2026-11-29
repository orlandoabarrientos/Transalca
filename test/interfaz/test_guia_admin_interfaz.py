from selenium.webdriver.common.by import By


class TestInterfazGuiaAdmin:
    def test_guia_admin_cargar_secciones_interactivas(self, admin_web):
        admin_web.ir("/admin/guide")
        assert "Guía Completa del Administrador" in admin_web.esperar("h4").text
        boton = admin_web.boton("Gestión de Clientes y Vehículos")
        assert boton.is_displayed()
        admin_web.clic(boton)
        assert len(admin_web.d.find_elements(By.CSS_SELECTOR, ".accordion-item, .card")) >= 1
