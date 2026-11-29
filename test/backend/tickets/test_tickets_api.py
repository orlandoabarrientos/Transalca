import pytest

from helpers.api_client import unique_letters


class TestTicketsSoporteApi:

    def test_flujo_completo_ticket_respuestas_estado_y_cierre(self, admin, cliente_a, cliente_b):
        creado = cliente_a.post(
            "/api/tickets/",
            json={"asunto": "Consulta pedido " + unique_letters(), "descripcion": "Necesito ayuda con mi compra", "prioridad": "alta"},
        )
        assert creado.status_code == 201, creado.text
        tid = creado.json()["id"]

        # Cliente propietario consulta su ticket; otro cliente recibe 403
        assert cliente_a.get(f"/api/tickets/{tid}").status_code == 200
        assert any(t["id"] == tid for t in cliente_a.get("/api/tickets/").json()["data"])
        assert cliente_b.get(f"/api/tickets/{tid}").status_code == 403
        assert cliente_b.post(f"/api/tickets/{tid}/reply", json={"mensaje": "Intruso"}).status_code == 403
        assert cliente_a.put(f"/api/tickets/{tid}/status", json={"estado": "cerrado"}).status_code == 403

        # Admin ve el ticket, responde, cliente responde, admin cambia estado a cerrado
        assert admin.get(f"/api/tickets/{tid}").status_code == 200
        assert admin.get("/api/tickets/stats").status_code == 200

        resp_admin = admin.post(f"/api/tickets/{tid}/reply", json={"mensaje": "Estamos revisando su pedido."})
        assert resp_admin.status_code == 201, resp_admin.text

        resp_cliente = cliente_a.post(f"/api/tickets/{tid}/reply", json={"mensaje": "Gracias por la pronta atencion."})
        assert resp_cliente.status_code == 201, resp_cliente.text

        st_proceso = admin.put(f"/api/tickets/{tid}/status", json={"estado": "en_revision"})
        assert st_proceso.status_code == 200

        st_cerrado = admin.put(f"/api/tickets/{tid}/status", json={"estado": "cerrado"})
        assert st_cerrado.status_code == 200

        # Ticket cerrado no admite nuevas respuestas
        assert cliente_a.post(f"/api/tickets/{tid}/reply", json={"mensaje": "Otro mensaje"}).status_code == 400
        assert admin.post(f"/api/tickets/{tid}/reply", json={"mensaje": "Otro mensaje admin"}).status_code == 400

    def test_filtros_mine_y_validaciones(self, admin, cliente_a):
        assert admin.get("/api/tickets/", params={"mine": "1"}).status_code == 200
        assert admin.get("/api/tickets/", params={"estado": "abierto", "prioridad": "alta"}).status_code == 200
        assert admin.get("/api/tickets/", params={"estado": "invalido"}).status_code == 400
        assert admin.get("/api/tickets/", params={"prioridad": "urgente_invalida"}).status_code == 400

        assert cliente_a.post("/api/tickets/", json={"asunto": ""}).status_code == 400
        assert cliente_a.post("/api/tickets/", json={"asunto": "A" * 301}).status_code == 400
        assert cliente_a.post("/api/tickets/", json={"asunto": "Prueba", "prioridad": "extrema"}).status_code == 400
        assert admin.get("/api/tickets/99999999").status_code == 404
        assert admin.put("/api/tickets/99999999/status", json={"estado": "abierto"}).status_code == 404
        assert admin.post("/api/tickets/99999999/reply", json={"mensaje": "hola"}).status_code == 404

    def test_ticket_respuesta_vacia_y_stats_cliente_denegado(self, admin, cliente_a, anon):
        tid = cliente_a.post("/api/tickets/", json={"asunto": "Ticket vacio " + unique_letters(), "descripcion": "Desc"}).json()["id"]
        assert cliente_a.post(f"/api/tickets/{tid}/reply", json={"mensaje": "   "}).status_code == 400
        assert cliente_a.get("/api/tickets/stats").status_code == 403
        assert anon.get("/api/tickets/").status_code == 401
