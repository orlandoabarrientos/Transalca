import pytest

from helpers.api_client import unique_cedula, unique_letters, unique_suffix


def _preparar_datos_servicio(admin, cliente_a):
    srv = admin.post(
        "/api/services/",
        json={
            "nombre": "ServMec " + unique_letters(),
            "descripcion": "Servicio mecanico de prueba",
            "precio": "40.00",
            "duracion_estimada": 60,
            "tipo": "general",
            "sucursal_ids": [1],
        },
    )
    assert srv.status_code == 200, srv.text
    servicio_id = srv.json()["id"]

    mec_ced = unique_cedula()
    mec = admin.post(
        "/api/mechanics/",
        data={
            "cedula": mec_ced,
            "nombre": "Pedro",
            "apellido": "Gomez",
            "telefono": "04141234567",
            "especialidad": "General",
        },
    )
    assert mec.status_code == 200, mec.text

    placa = "SM" + unique_suffix()[:5].upper()
    veh = admin.post(
        "/api/vehicles/",
        json={
            "placa": placa,
            "marca": "Chevrolet",
            "modelo": "Aveo",
            "anio": 2018,
            "color": "Azul",
            "cliente_cedula": cliente_a.info["cedula"],
        },
    )
    assert veh.status_code == 201, veh.text
    return {"servicio_id": servicio_id, "mecanico_cedula": mec_ced, "cliente_cedula": cliente_a.info["cedula"], "placa": placa}


class TestServicioMecanicoApi:

    def test_ciclo_asignar_completar_genera_comision_y_protege_eliminacion(self, admin, cliente_a):
        datos = _preparar_datos_servicio(admin, cliente_a)

        creado = admin.post(
            "/api/service-mechanics/",
            json={
                "servicio_id": datos["servicio_id"],
                "cliente_cedula": datos["cliente_cedula"],
                "vehiculo_placa": datos["placa"],
                "mecanico_cedula": datos["mecanico_cedula"],
                "porcentaje_comision": 25,
                "observaciones": "Revision inicial",
            },
        )
        assert creado.status_code == 200, creado.text
        aid = creado.json()["id"]

        assert any(a["id"] == aid for a in admin.get("/api/service-mechanics/").json()["data"])
        assert admin.get(f"/api/service-mechanics/{aid}").status_code == 200

        upd = admin.put(
            f"/api/service-mechanics/{aid}",
            json={
                "servicio_id": datos["servicio_id"],
                "cliente_cedula": datos["cliente_cedula"],
                "vehiculo_placa": datos["placa"],
                "mecanico_cedula": datos["mecanico_cedula"],
                "observaciones": "Observacion actualizada",
            },
        )
        assert upd.status_code == 200, upd.text

        en_proceso = admin.put(f"/api/service-mechanics/{aid}/status", json={"estado": "en_proceso"})
        assert en_proceso.status_code == 200, en_proceso.text

        completado = admin.put(f"/api/service-mechanics/{aid}/status", json={"estado": "completado", "porcentaje_comision": 30})
        assert completado.status_code == 200, completado.text
        assert completado.json().get("commission_id") is not None

        # No se puede eliminar un servicio completado (protege comision)
        elim_bloqueada = admin.delete(f"/api/service-mechanics/{aid}")
        assert elim_bloqueada.status_code == 400

    def test_asignar_mecanico_y_eliminar_pendiente(self, admin, cliente_a):
        datos = _preparar_datos_servicio(admin, cliente_a)
        creado = admin.post(
            "/api/service-mechanics/",
            json={
                "servicio_id": datos["servicio_id"],
                "cliente_cedula": datos["cliente_cedula"],
                "vehiculo_placa": datos["placa"],
                "observaciones": "Sin mecanico aun",
            },
        )
        assert creado.status_code == 200, creado.text
        aid = creado.json()["id"]

        asig = admin.put(
            f"/api/service-mechanics/{aid}/mechanic",
            json={"mecanico_cedula": datos["mecanico_cedula"], "porcentaje_comision": 20, "confirmar": True},
        )
        assert asig.status_code == 200, asig.text

        assert admin.delete(f"/api/service-mechanics/{aid}").status_code == 200

    def test_validaciones_e_inexistente(self, admin):
        assert admin.get("/api/service-mechanics/99999999").status_code == 404
        assert admin.put("/api/service-mechanics/99999999/status", json={"estado": "en_proceso"}).status_code == 404
        assert admin.put("/api/service-mechanics/99999999/mechanic", json={"mecanico_cedula": "V-07224157"}).status_code == 404
        assert admin.delete("/api/service-mechanics/99999999").status_code == 404

        assert admin.post("/api/service-mechanics/", json={"porcentaje_comision": 0}).status_code == 400
        assert admin.post("/api/service-mechanics/", json={"porcentaje_comision": 150}).status_code == 400
        assert admin.post("/api/service-mechanics/", json={"porcentaje_comision": "abc"}).status_code == 400

    def test_autorizacion_cliente_denegada(self, cliente_compartido, anon):
        assert anon.get("/api/service-mechanics/").status_code == 401
        assert cliente_compartido.get("/api/service-mechanics/").status_code == 403
        assert cliente_compartido.post("/api/service-mechanics/", json={}).status_code == 403
