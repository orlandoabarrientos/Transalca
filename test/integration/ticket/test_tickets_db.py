import uuid

import pytest

from helpers.test_data import TEST_USERS


def _crear_ticket(cliente, **overrides):
    data = {"asunto": "Consulta de prueba", "descripcion": "Detalle del problema", "prioridad": "media"}
    data.update(overrides)
    return cliente.post("/api/tickets/", json=data)


def _ticket_id(response):
    assert response.status_code == 201, response.get_json()
    return response.get_json()["id"]


class TestTickets:

    def test_cliente_crea_ticket_asociado_a_su_cedula(self, cliente_a, db):
        tid = _ticket_id(_crear_ticket(cliente_a))
        with db["transalca"].cursor() as cursor:
            cursor.execute("SELECT cliente_cedula, prioridad_ticket FROM tickets_soporte WHERE id_ticket_soporte = %s", (tid,))
            assert cursor.fetchone() == {"cliente_cedula": cliente_a.info["cedula"], "prioridad_ticket": "media"}

    def test_cliente_no_puede_crear_ticket_a_nombre_de_otro(self, cliente_a, cliente_b, db):
        tid = _ticket_id(_crear_ticket(cliente_a, cliente_cedula=cliente_b.info["cedula"]))
        with db["transalca"].cursor() as cursor:
            cursor.execute("SELECT cliente_cedula FROM tickets_soporte WHERE id_ticket_soporte = %s", (tid,))
            assert cursor.fetchone()["cliente_cedula"] == cliente_a.info["cedula"]

    @pytest.mark.parametrize("payload, esperado", [
        ({"asunto": ""}, 400),
        ({"asunto": None}, 400),
        ({"asunto": "Valido", "prioridad": "urgentisima"}, 400),
    ])
    def test_datos_invalidos_devuelven_400(self, cliente_a, payload, esperado):
        assert cliente_a.post("/api/tickets/", json=payload).status_code == esperado

    def test_cliente_no_puede_ver_ni_responder_ticket_ajeno(self, cliente_a, cliente_b):
        tid = _ticket_id(_crear_ticket(cliente_a))
        assert cliente_b.get(f"/api/tickets/{tid}").status_code == 403
        assert cliente_b.post(f"/api/tickets/{tid}/reply", json={"mensaje": "hola"}).status_code == 403

    def test_listado_del_cliente_solo_incluye_sus_tickets(self, cliente_a, cliente_b):
        tid = _ticket_id(_crear_ticket(cliente_a))
        ids_b = [t["id"] for t in cliente_b.get("/api/tickets/").get_json()["data"]]
        assert tid not in ids_b
        ids_a = [t["id"] for t in cliente_a.get("/api/tickets/").get_json()["data"]]
        assert tid in ids_a

    def test_cliente_no_puede_cambiar_el_estado(self, cliente_a):
        tid = _ticket_id(_crear_ticket(cliente_a))
        assert cliente_a.put(f"/api/tickets/{tid}/status", json={"estado": "cerrado"}).status_code == 403

    def test_empleado_cambia_el_estado_y_se_persiste(self, cliente_a, admin, db):
        tid = _ticket_id(_crear_ticket(cliente_a))
        assert admin.put(f"/api/tickets/{tid}/status", json={"estado": "resuelto"}).status_code == 200
        with db["transalca"].cursor() as cursor:
            cursor.execute("SELECT estado FROM tickets_soporte WHERE id_ticket_soporte = %s", (tid,))
            assert cursor.fetchone()["estado"] == "resuelto"

    def test_estado_invalido_devuelve_400(self, cliente_a, admin):
        tid = _ticket_id(_crear_ticket(cliente_a))
        assert admin.put(f"/api/tickets/{tid}/status", json={"estado": "inventado"}).status_code == 400


class TestTicketsDelPersonal:

    def test_un_empleado_abre_un_ticket_a_su_nombre_desde_ayuda(self, admin, db):
        tid = _ticket_id(_crear_ticket(admin, asunto="Consulta del personal"))
        with db["transalca"].cursor() as cursor:
            cursor.execute("SELECT cliente_cedula FROM tickets_soporte WHERE id_ticket_soporte = %s", (tid,))
            assert cursor.fetchone()["cliente_cedula"] == TEST_USERS["admin"]["cedula"]
        assert admin.get(f"/api/tickets/{tid}").status_code == 200

    def test_mis_conversaciones_solo_lista_las_propias(self, admin, cliente_a):
        ajeno = _ticket_id(_crear_ticket(cliente_a))
        propio = _ticket_id(_crear_ticket(admin, asunto="Ticket propio del administrador"))
        ids_mios = [t["id"] for t in admin.get("/api/tickets/", query_string={"mine": 1}).get_json()["data"]]
        assert propio in ids_mios and ajeno not in ids_mios
        ids_todos = [t["id"] for t in admin.get("/api/tickets/").get_json()["data"]]
        assert propio in ids_todos and ajeno in ids_todos

    def test_un_empleado_sin_permiso_de_tickets_solo_ve_los_suyos(self, vendedor, cliente_a):
        ajeno = _ticket_id(_crear_ticket(cliente_a))
        propio = _ticket_id(_crear_ticket(vendedor, asunto="Consulta del vendedor"))
        ids = [t["id"] for t in vendedor.get("/api/tickets/").get_json()["data"]]
        assert propio in ids and ajeno not in ids
        assert vendedor.get(f"/api/tickets/{ajeno}").status_code == 403
        assert vendedor.post(f"/api/tickets/{ajeno}/reply", json={"mensaje": "hola"}).status_code == 403

    def test_la_respuesta_del_dueno_se_marca_como_cliente_y_la_de_soporte_como_admin(self, admin, cliente_a, db):
        tid = _ticket_id(_crear_ticket(cliente_a))
        assert cliente_a.post(f"/api/tickets/{tid}/reply", json={"mensaje": "Sigo esperando"}).status_code == 201
        assert admin.post(f"/api/tickets/{tid}/reply", json={"mensaje": "Ya lo revisamos"}).status_code == 201
        with db["transalca"].cursor() as cursor:
            cursor.execute("SELECT autor_tipo FROM ticket_respuestas WHERE ticket_id = %s ORDER BY id_ticket_respuesta", (tid,))
            assert [fila["autor_tipo"] for fila in cursor.fetchall()] == ["cliente", "admin"]

    def test_un_ticket_cerrado_no_admite_respuestas(self, admin, cliente_a):
        tid = _ticket_id(_crear_ticket(cliente_a))
        assert admin.put(f"/api/tickets/{tid}/status", json={"estado": "cerrado"}).status_code == 200
        assert cliente_a.post(f"/api/tickets/{tid}/reply", json={"mensaje": "hola"}).status_code == 400

    @pytest.mark.parametrize("mensaje", ["", "   ", None, 5, ["x"]])
    def test_respuesta_invalida_devuelve_400(self, cliente_a, mensaje):
        tid = _ticket_id(_crear_ticket(cliente_a))
        assert cliente_a.post(f"/api/tickets/{tid}/reply", json={"mensaje": mensaje}).status_code == 400

    def test_asunto_demasiado_largo_devuelve_400(self, cliente_a):
        assert _crear_ticket(cliente_a, asunto="A" * 301).status_code == 400

    def test_no_se_puede_referenciar_el_vehiculo_de_otro_cliente(self, cliente_a, cliente_b):
        placa = "T" + uuid.uuid4().hex[:6].upper()
        creado = cliente_b.post("/api/vehicles/", json={
            "marca": "Ford", "modelo": "Ka", "anio": 2010, "placa": placa, "cliente_cedula": cliente_b.info["cedula"],
        })
        assert creado.status_code == 201
        assert _crear_ticket(cliente_a, vehiculo_id=placa).status_code == 400
        assert _crear_ticket(cliente_b, vehiculo_id=placa).status_code == 201
