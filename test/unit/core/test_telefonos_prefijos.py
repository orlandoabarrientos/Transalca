import re
from pathlib import Path

import pytest

from config import constants
from config.validation import PHONE_PREFIXES, PHONE_RE, normalize_phone

ROOT = Path(__file__).resolve().parents[3]
PERMITIDOS = ("0412", "0414", "0416", "0422", "0424", "0426")
NO_PERMITIDOS = (
    "0400", "0401", "0410", "0411", "0413", "0415", "0417", "0418", "0419",
    "0420", "0421", "0423", "0425", "0427", "0428", "0429", "0430", "0499",
    "0212", "0251", "0241", "0261", "0800", "0900",
)

FORMULARIOS_TELEFONO = (
    "views/admin/clients.html",
    "views/admin/companies.html",
    "views/admin/mechanics.html",
    "views/admin/profile.html",
    "views/admin/sucursales.html",
    "views/admin/suppliers.html",
    "views/admin/users.html",
    "views/auth/register.html",
    "views/client/profile.html",
)
JS_PREFIJOS = ("public/js/admin_common.js", "public/js/client_common.js")


def test_lista_de_prefijos_del_backend():
    assert tuple(PHONE_PREFIXES) == PERMITIDOS


@pytest.mark.parametrize("prefijo", PERMITIDOS)
@pytest.mark.parametrize("numero", ["0000000", "1234567", "9999999"])
def test_prefijo_permitido_con_7_digitos_es_valido(prefijo, numero):
    errors = {}
    assert normalize_phone(errors, prefijo + numero) == prefijo + numero
    assert errors == {}


@pytest.mark.parametrize("prefijo", PERMITIDOS)
def test_prefijo_permitido_con_separadores_se_normaliza(prefijo):
    errors = {}
    assert normalize_phone(errors, f"({prefijo}) 123-45-67") == f"{prefijo}1234567"
    assert errors == {}


@pytest.mark.parametrize("prefijo", NO_PERMITIDOS)
def test_prefijo_no_permitido_se_rechaza(prefijo):
    errors = {}
    assert normalize_phone(errors, prefijo + "1234567") == ""
    assert "0412, 0414, 0416, 0422, 0424 o 0426" in errors["telefono"]


@pytest.mark.parametrize("prefijo", NO_PERMITIDOS)
def test_prefijo_no_permitido_se_rechaza_aunque_sea_opcional(prefijo):
    errors = {}
    normalize_phone(errors, prefijo + "1234567", required=False)
    assert "telefono" in errors


@pytest.mark.parametrize("prefijo", PERMITIDOS)
@pytest.mark.parametrize("numero", ["", "1", "123456", "12345678", "123456789"])
def test_longitud_distinta_de_11_digitos_se_rechaza(prefijo, numero):
    errors = {}
    assert normalize_phone(errors, prefijo + numero) == ""
    assert "telefono" in errors


@pytest.mark.parametrize("valor", [
    "+584121234567", "584121234567", "4121234567", "0412123456a", "0412 123 456 7 8",
    "04l21234567", "0412.1234567", "٠٤١٢١٢٣٤٥٦٧", "0412١٢٣٤٥٦٧", "0412１２３４５６７",
])
def test_formatos_invalidos_se_rechazan(valor):
    errors = {}
    assert normalize_phone(errors, valor) == ""
    assert "telefono" in errors


def test_maximo_11_digitos():
    assert PHONE_RE.fullmatch("04121234567")
    assert not PHONE_RE.fullmatch("041212345678")
    assert not PHONE_RE.fullmatch("0412123456")


def test_regex_de_constantes_coincide_con_la_validacion():
    regex = re.compile(constants.PHONE_REGEX)
    for prefijo in PERMITIDOS:
        assert regex.fullmatch(prefijo + "1234567")
    for prefijo in NO_PERMITIDOS:
        assert not regex.fullmatch(prefijo + "1234567")


@pytest.mark.parametrize("archivo", JS_PREFIJOS)
def test_prefijos_del_frontend(archivo):
    texto = (ROOT / archivo).read_text(encoding="utf-8")
    encontrado = re.search(r"PHONE_PREFIXES\s*=\s*\[([^\]]*)\]", texto)
    assert encontrado, archivo
    assert tuple(re.findall(r"'(\d{4})'", encontrado.group(1))) == PERMITIDOS


def test_regex_del_perfil_de_cliente():
    texto = (ROOT / "public/js/client_profile.js").read_text(encoding="utf-8")
    patron = re.search(r"PHONE_REGEX_PROFILE\s*=\s*/(.+?)/;", texto).group(1)
    regex = re.compile(patron)
    for prefijo in PERMITIDOS:
        assert regex.fullmatch(prefijo + "1234567")
    for prefijo in NO_PERMITIDOS:
        assert not regex.fullmatch(prefijo + "1234567")
    assert not regex.fullmatch("041212345678")


@pytest.mark.parametrize("archivo", FORMULARIOS_TELEFONO)
def test_formularios_ofrecen_solo_los_6_prefijos_y_7_digitos(archivo):
    html = (ROOT / archivo).read_text(encoding="utf-8")
    selects = re.findall(r'<select[^>]*phone-prefix-select[^>]*>(.*?)</select>', html, re.S)
    assert selects, f"{archivo} no tiene selector de prefijo"
    for opciones in selects:
        assert tuple(re.findall(r'<option value="(\d+)"', opciones)) == PERMITIDOS
    campos = re.findall(r'<input[^>]*id="(?:fTelefono|repTelefono|telefono|regTelefono)"[^>]*>', html)
    assert campos, f"{archivo} no tiene campo de telefono"
    for campo in campos:
        assert 'maxlength="7"' in campo
