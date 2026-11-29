from helpers.api_client import unique_letters


class TestNotificacionesApi:

    def test_flujo_notificacion_leer_marcar_todas_y_eliminar(self, admin, cliente_a, cliente_b):
        # Generar notificacion real para cliente_a respondiendo su ticket
        tid = cliente_a.post(
            "/api/tickets/",
            json={"asunto": "Notif " + unique_letters(), "descripcion": "Prueba notificacion"},
        ).json()["id"]
        assert admin.post(f"/api/tickets/{tid}/reply", json={"mensaje": "Respuesta que genera notificacion"}).status_code == 201
        assert admin.put(f"/api/tickets/{tid}/status", json={"estado": "en_revision"}).status_code == 200

        unread = cliente_a.get("/api/notifications/unread")
        assert unread.status_code == 200
        assert unread.json()["count"] >= 2
        lista_unread = unread.json()["data"]
        nid_1 = lista_unread[0]["id"]

        conteo = cliente_a.get("/api/notifications/count")
        assert conteo.status_code == 200
        assert conteo.json()["count"] >= 2

        # Marcar una notificacion como leida
        assert cliente_a.put(f"/api/notifications/{nid_1}/read").status_code == 200
        assert cliente_a.get("/api/notifications/count").json()["count"] == conteo.json()["count"] - 1

        # Otro cliente no puede eliminar la notificacion de cliente_a (no afecta sus registros)
        assert cliente_b.delete(f"/api/notifications/{nid_1}").status_code == 200
        assert any(n["id"] == nid_1 for n in cliente_a.get("/api/notifications/").json()["data"])

        # Marcar todas como leidas
        assert cliente_a.put("/api/notifications/read-all").status_code == 200
        assert cliente_a.get("/api/notifications/count").json()["count"] == 0

        # Eliminar notificacion propia
        assert cliente_a.delete(f"/api/notifications/{nid_1}").status_code == 200
        assert all(n["id"] != nid_1 for n in cliente_a.get("/api/notifications/").json()["data"])

    def test_acceso_admin_y_sin_sesion(self, admin, anon):
        assert anon.get("/api/notifications/").status_code == 401
        assert anon.get("/api/notifications/unread").status_code == 401
        assert anon.put("/api/notifications/read-all").status_code == 401
        assert admin.get("/api/notifications/").status_code == 200
        assert admin.get("/api/notifications/count").status_code == 200
