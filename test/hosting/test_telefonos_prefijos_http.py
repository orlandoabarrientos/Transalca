import re
import uuid

import pytest

PERMITIDOS = ("0412", "0414", "0416", "0422", "0424", "0426")
NO_PERMITIDOS = ("0410", "0411", "0413", "0415", "0417", "0418", "0419", "0420",
                 "0421", "0423", "0425", "0427", "0428", "0429", "0499", "0212", "0251")


def _registro(anon, telefono):
    sufijo = uuid.uuid4().hex[:8]
    payload = {
        "nombre": "Prueba",
        "apellido": "Telefono",
        "cedula": "V-" + str(uuid.uuid4().int % 90000000 + 10000000),
        "telefono": telefono,
        "email": f"telefono.{sufijo}@transalca.test",
        "direccion": "Prueba",
        "password": "Prueba123!",
        "confirm_password": "NoCoincide123!",
    }
    response = anon.post("/auth/do_register", json=payload)
    assert response.status_code == 400, response.text
    body = response.json()
    assert "confirm_password" in body.get("errors", {}), body
    return body["errors"]


@pytest.mark.parametrize("prefijo", PERMITIDOS)
def test_prefijo_permitido_no_da_error_de_telefono(anon, prefijo):
    errores = _registro(anon, prefijo + "1234567")
    assert "telefono" not in errores


@pytest.mark.parametrize("prefijo", NO_PERMITIDOS)
def test_prefijo_no_permitido_da_error_de_telefono(anon, prefijo):
    errores = _registro(anon, prefijo + "1234567")
    assert "0412, 0414, 0416, 0422, 0424 o 0426" in errores["telefono"]


@pytest.mark.parametrize("numero", ["123456", "12345678", "1234567890"])
def test_longitud_distinta_a_7_digitos_tras_el_prefijo_da_error(anon, numero):
    errores = _registro(anon, "0412" + numero)
    assert "telefono" in errores


def test_pagina_de_registro_ofrece_solo_los_6_prefijos(anon):
    response = anon.get("/auth/register")
    assert response.status_code == 200
    html = response.text
    select = re.search(r'<select[^>]*id="regTelefonoPrefijo"[^>]*>(.*?)</select>', html, re.S)
    assert select, "no se encontro el selector de prefijo"
    assert tuple(re.findall(r'<option value="(\d+)"', select.group(1))) == PERMITIDOS
    campo = re.search(r'<input[^>]*id="regTelefono"[^>]*>', html).group(0)
    assert 'maxlength="7"' in campo


def test_javascript_publicado_usa_los_6_prefijos(anon):
    for ruta in ("/public/js/admin_common.js", "/public/js/client_common.js"):
        response = anon.get(ruta)
        assert response.status_code == 200, ruta
        lista = re.search(r"PHONE_PREFIXES\s*=\s*\[([^\]]*)\]", response.text).group(1)
        assert tuple(re.findall(r"'(\d{4})'", lista)) == PERMITIDOS, ruta
