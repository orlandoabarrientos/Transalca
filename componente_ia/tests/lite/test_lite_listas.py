import pytest

from componente_ia.lite.lite_inventory_handler import paginar
from componente_ia.lite.lite_response_templates import product_line

from .conftest import respond


def _baterias(cantidad):
    return [{"codigo": f"B-{i:03d}", "nombre": f"Bateria Prueba {i:02d} - 1100", "modelo": f"M{i:02d}",
             "descripcion": "Bateria", "precio": 100.0 + i, "stock": 2, "categoria": "Baterias",
             "marca": "Prueba", "sucursal_nombre": "Centro"} for i in range(1, cantidad + 1)]


def _items(respuesta):
    return [linea for linea in respuesta.splitlines() if linea.startswith("• ")]


@pytest.mark.parametrize("total,mostrados,pendientes", [(1, 1, 0), (4, 4, 0), (10, 10, 0), (11, 11, 0), (13, 13, 0), (14, 10, 4), (30, 10, 20)])
def test_paginar_muestra_hasta_diez_o_todas_si_faltan_tres(total, mostrados, pendientes):
    vistos, resto = paginar(list(range(total)))
    assert (len(vistos), len(resto)) == (mostrados, pendientes)


def test_si_hay_cuatro_muestra_las_cuatro(assistant_factory):
    asistente = assistant_factory(products=_baterias(4))
    respuesta = respond(asistente, "tienen baterias 1100?")["respuesta"]
    assert "encontré 4 baterías:" in respuesta
    assert len(_items(respuesta)) == 4
    assert "más opciones" not in respuesta


def test_trece_se_muestran_completas(assistant_factory):
    asistente = assistant_factory(products=_baterias(13))
    respuesta = respond(asistente, "tienen baterias 1100?")["respuesta"]
    assert len(_items(respuesta)) == 13
    assert "Hay" not in respuesta


def test_mas_de_trece_pagina_y_pide_mas_opciones(assistant_factory):
    asistente = assistant_factory(products=_baterias(25))
    primera = respond(asistente, "tienen baterias 1100?", session="paginas")
    assert "Estas son las primeras 10:" in primera["respuesta"]
    assert len(_items(primera["respuesta"])) == 10
    assert "Hay 15 opciones más" in primera["respuesta"] and "«más opciones»" in primera["respuesta"]

    segunda = respond(asistente, "más opciones", session="paginas")
    assert segunda["intent"] == "more_options"
    assert "Aquí tienes 10 opciones más:" in segunda["respuesta"] and "Hay 5 opciones más" in segunda["respuesta"]
    assert not set(_items(primera["respuesta"])) & set(_items(segunda["respuesta"]))

    tercera = respond(asistente, "muéstrame más", session="paginas")
    assert "Aquí tienes las 5 opciones que faltaban:" in tercera["respuesta"]
    assert len(_items(tercera["respuesta"])) == 5

    cuarta = respond(asistente, "más opciones", session="paginas")
    assert "No tengo más opciones" in cuarta["respuesta"]


def test_paginas_sucesivas_con_muchas_opciones(assistant_factory):
    asistente = assistant_factory(products=_baterias(33))
    respond(asistente, "tienen baterias 1100?", session="largas")
    segunda = respond(asistente, "ver más", session="largas")["respuesta"]
    assert "Aquí tienes 10 opciones más:" in segunda and "Hay 13 opciones más" in segunda
    tercera = respond(asistente, "las demás", session="largas")["respuesta"]
    assert len(_items(tercera)) == 13 and "Hay" not in tercera


def test_mas_opciones_sin_busqueda_previa(assistant_factory):
    asistente = assistant_factory(products=_baterias(3))
    respuesta = respond(asistente, "más opciones", session="vacia")["respuesta"]
    assert "No tengo más opciones" in respuesta


def test_formato_de_producto_en_tarjeta():
    linea = product_line({"nombre": "Bateria X", "precio": 10.0, "stock": 3, "sucursal": "Centro",
                          "inventory_provenance": {"synthetic_inventory_mode": False}})
    assert linea == "• **Bateria X**\n  $10.00 · 3 disponibles · Centro"


def test_producto_agotado_no_muestra_sucursal():
    linea = product_line({"nombre": "Bateria X", "precio": 10.0, "stock": 0, "sucursal": "Centro",
                          "inventory_provenance": {"synthetic_inventory_mode": False}})
    assert "agotado" in linea and "Centro" not in linea
