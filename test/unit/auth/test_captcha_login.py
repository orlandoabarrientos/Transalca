import pytest
import requests

from config import config
from model import turnstile_service

SITE = "0x4AAAAAAA-sitio-prueba"
SECRETO = "0x4AAAAAAA-secreto-prueba"
LOGIN = {"email": "admin@transalca.com", "password": "Admin123!"}
HOST = "transalcagroup.com"
VALIDO = {"success": True, "error-codes": [], "hostname": HOST, "action": "login"}
RECHAZADO = {"success": False, "error-codes": ["invalid-input-response"]}
SONDA_OK = {"success": False, "error-codes": ["invalid-input-response"]}


class _Respuesta:
    def __init__(self, cuerpo, status_code=200):
        self._cuerpo = cuerpo
        self.status_code = status_code
        self.content = b"{}"

    def json(self):
        if isinstance(self._cuerpo, Exception):
            raise self._cuerpo
        return self._cuerpo


@pytest.fixture(autouse=True)
def estado_limpio(monkeypatch):
    monkeypatch.setattr(config, "TURNSTILE_HOSTNAMES", (HOST,), raising=False)
    turnstile_service.reset_state()
    yield
    turnstile_service.reset_state()


@pytest.fixture
def captcha_activo(monkeypatch):
    monkeypatch.setattr(config, "TURNSTILE_ENABLED", True)
    monkeypatch.setattr(config, "TURNSTILE_SITE_KEY", SITE)
    monkeypatch.setattr(config, "TURNSTILE_SECRET_KEY", SECRETO)


@pytest.fixture
def cloudflare(monkeypatch):
    llamadas = []

    def _salida(resultado):
        if isinstance(resultado, Exception) and not isinstance(resultado, ValueError):
            raise resultado
        if isinstance(resultado, tuple):
            return _Respuesta(*resultado)
        return _Respuesta(resultado)

    def responder(resultado, sonda=SONDA_OK):
        def _post(url, data=None, timeout=None):
            llamadas.append({"url": url, "data": data, "timeout": timeout})
            if data["response"] == "health-check-transalca":
                return _salida(sonda)
            return _salida(resultado)
        monkeypatch.setattr(turnstile_service.requests, "post", _post)
        return llamadas
    return responder


def tokens_reales(llamadas):
    return [ll for ll in llamadas if ll["data"]["response"] != "health-check-transalca"]


@pytest.fixture
def login_falso(monkeypatch):
    from controller import auth_controller

    usuario = {"id": 1, "cedula": "V-10000000", "nombre": "Admin", "apellido": "Sistema", "email": LOGIN["email"],
               "tipo": "admin", "foto_perfil": None, "estado": 1}

    def _ejecutar(accion, *args):
        if accion == "validate_login":
            return args[0]["email"], args[0]["password"]
        if accion == "login":
            return usuario
        return []
    monkeypatch.setattr(auth_controller.model, "ejecutar", _ejecutar)
    auth_controller.login_throttle._attempts.clear()


class TestServicioTurnstile:
    def test_sin_claves_el_captcha_esta_desactivado(self, monkeypatch):
        monkeypatch.setattr(config, "TURNSTILE_ENABLED", True)
        monkeypatch.setattr(config, "TURNSTILE_SITE_KEY", "")
        monkeypatch.setattr(config, "TURNSTILE_SECRET_KEY", "")
        assert turnstile_service.is_enabled() is False
        assert turnstile_service.public_config() == {"enabled": False, "site_key": ""}

    def test_la_configuracion_publica_no_expone_el_secreto(self, captcha_activo):
        datos = turnstile_service.public_config()
        assert datos == {"enabled": True, "site_key": SITE}
        assert SECRETO not in str(datos)

    def test_token_aceptado_por_cloudflare(self, captcha_activo, cloudflare):
        llamadas = cloudflare(VALIDO)
        assert turnstile_service.check("token-valido", "10.0.0.5") == (turnstile_service.OK, [])
        assert llamadas[0]["url"] == config.TURNSTILE_VERIFY_URL
        assert llamadas[0]["data"] == {"secret": SECRETO, "response": "token-valido", "remoteip": "10.0.0.5"}
        assert llamadas[0]["timeout"] == turnstile_service.VERIFY_TIMEOUT

    def test_token_rechazado_por_cloudflare(self, captcha_activo, cloudflare):
        cloudflare(RECHAZADO)
        assert turnstile_service.check("token-falso")[0] == turnstile_service.INVALID

    @pytest.mark.parametrize("codigo", ["timeout-or-duplicate", "invalid-input-response", "invalid-input-secret"])
    def test_rechazos_normales_de_cloudflare_no_abren_el_login(self, captcha_activo, cloudflare, codigo):
        cloudflare({"success": False, "error-codes": [codigo]})
        assert turnstile_service.check("token")[0] == turnstile_service.INVALID

    def test_token_de_otro_dominio_se_rechaza(self, captcha_activo, cloudflare):
        cloudflare({**VALIDO, "hostname": "sitio-atacante.com"})
        assert turnstile_service.check("token") == (turnstile_service.INVALID, ["hostname-mismatch"])

    def test_token_de_otra_accion_se_rechaza(self, captcha_activo, cloudflare):
        cloudflare({**VALIDO, "action": "registro"})
        assert turnstile_service.check("token") == (turnstile_service.INVALID, ["action-mismatch"])

    @pytest.mark.parametrize("token", ["", None])
    def test_sin_token_y_cloudflare_funcionando_se_exige(self, captcha_activo, cloudflare, token):
        llamadas = cloudflare(VALIDO)
        assert turnstile_service.check(token)[0] == turnstile_service.MISSING
        assert tokens_reales(llamadas) == []

    def test_token_demasiado_largo_no_llama_a_cloudflare(self, captcha_activo, cloudflare):
        llamadas = cloudflare(VALIDO)
        assert turnstile_service.check("x" * 2049)[0] == turnstile_service.INVALID
        assert llamadas == []

    @pytest.mark.parametrize("campo", ["cf_turnstile_response", "cf-turnstile-response", "captcha"])
    def test_acepta_los_nombres_de_campo_del_token(self, campo):
        assert turnstile_service.token_from({campo: " abc "}) == "abc"

    def test_token_de_un_cuerpo_que_no_es_objeto(self):
        assert turnstile_service.token_from(["no", "es", "objeto"]) == ""

    def test_verify_compatible(self, captcha_activo, cloudflare):
        cloudflare(VALIDO)
        assert turnstile_service.verify("token") == (True, [])
        cloudflare(requests.ConnectionError("sin red"))
        assert turnstile_service.verify("token") == (False, ["internal-error"])


class TestCloudflareCaido:
    @pytest.mark.parametrize("caida", [
        requests.ConnectionError("sin red"),
        requests.Timeout("lento"),
        ({"success": False}, 503),
        ValueError("no es json"),
        {"success": False, "error-codes": ["internal-error"]},
    ])
    def test_caida_confirmada_permite_entrar_sin_captcha(self, captcha_activo, cloudflare, caida):
        cloudflare(caida, sonda=caida)
        assert turnstile_service.check("token")[0] == turnstile_service.DEGRADED

    def test_falla_aislada_sin_confirmar_no_abre_el_login(self, captcha_activo, cloudflare):
        cloudflare(requests.ConnectionError("hipo de red"), sonda=SONDA_OK)
        assert turnstile_service.check("token") == (turnstile_service.INVALID, ["internal-error"])

    def test_sin_token_solo_pasa_si_el_servidor_confirma_la_caida(self, captcha_activo, cloudflare):
        cloudflare(VALIDO, sonda=requests.ConnectionError("caido"))
        assert turnstile_service.check("")[0] == turnstile_service.DEGRADED

    def test_la_caida_se_recuerda_y_no_se_consulta_en_cada_intento(self, captcha_activo, cloudflare):
        llamadas = cloudflare(requests.ConnectionError("caido"), sonda=requests.ConnectionError("caido"))
        turnstile_service.check("")
        antes = len(llamadas)
        for _ in range(5):
            assert turnstile_service.check("")[0] == turnstile_service.DEGRADED
        assert len(llamadas) == antes

    def test_al_vencer_el_modo_degradado_se_vuelve_a_exigir(self, captcha_activo, cloudflare, monkeypatch):
        cloudflare(VALIDO, sonda=requests.ConnectionError("caido"))
        assert turnstile_service.check("")[0] == turnstile_service.DEGRADED
        cloudflare(VALIDO, sonda=SONDA_OK)
        monkeypatch.setattr(turnstile_service, "OUTAGE_SECONDS", 0)
        assert turnstile_service.check("")[0] == turnstile_service.MISSING

    def test_la_salud_se_guarda_en_cache_para_formularios_sin_token(self, captcha_activo, cloudflare):
        llamadas = cloudflare(VALIDO)
        for _ in range(20):
            assert turnstile_service.check("")[0] == turnstile_service.MISSING
        assert len(llamadas) == 1

    def test_limite_de_intentos_sin_captcha_por_ip(self, captcha_activo):
        limite = turnstile_service.DEGRADED_PER_IP[0]
        assert all(turnstile_service.allow_degraded("1.1.1.1") for _ in range(limite))
        assert turnstile_service.allow_degraded("1.1.1.1") is False
        assert turnstile_service.allow_degraded("2.2.2.2") is True

    def test_limite_de_verificaciones_por_ip(self, captcha_activo, cloudflare):
        cloudflare(RECHAZADO)
        limite = turnstile_service.VERIFY_PER_IP[0]
        for _ in range(limite):
            assert turnstile_service.check("token", "3.3.3.3")[0] == turnstile_service.INVALID
        assert turnstile_service.check("token", "3.3.3.3")[0] == turnstile_service.LIMITED
        assert turnstile_service.check("token", "4.4.4.4")[0] == turnstile_service.INVALID


class TestLoginConCaptcha:
    def test_la_ruta_de_configuracion_es_publica(self, client, captcha_activo):
        respuesta = client.get("/auth/captcha-config")
        assert respuesta.status_code == 200
        assert respuesta.get_json() == {"status": "success", "enabled": True, "site_key": SITE}

    def test_login_sin_captcha_devuelve_400(self, client, captcha_activo, cloudflare, login_falso):
        llamadas = cloudflare(VALIDO)
        respuesta = client.post("/auth/do_login", json=LOGIN)
        assert respuesta.status_code == 400
        assert respuesta.get_json()["captcha"] == "required"
        assert tokens_reales(llamadas) == []

    def test_login_con_captcha_invalido_devuelve_400(self, client, captcha_activo, cloudflare, login_falso):
        cloudflare(RECHAZADO)
        respuesta = client.post("/auth/do_login", json={**LOGIN, "cf_turnstile_response": "token-falso"})
        assert respuesta.status_code == 400
        assert respuesta.get_json()["captcha"] == "invalid"
        with client.session_transaction() as sesion:
            assert "user_id" not in sesion

    def test_login_con_captcha_valido_inicia_sesion(self, client, captcha_activo, cloudflare, login_falso):
        llamadas = cloudflare(VALIDO)
        respuesta = client.post("/auth/do_login", json={**LOGIN, "cf_turnstile_response": "token-valido"})
        assert respuesta.status_code == 200
        assert respuesta.get_json()["status"] == "success"
        assert llamadas[0]["data"]["response"] == "token-valido"
        with client.session_transaction() as sesion:
            assert sesion["user_id"] == 1

    def test_con_cloudflare_caido_el_login_no_pide_captcha(self, client, captcha_activo, cloudflare, login_falso):
        cloudflare(requests.ConnectionError("caido"), sonda=requests.ConnectionError("caido"))
        respuesta = client.post("/auth/do_login", json=LOGIN)
        assert respuesta.status_code == 200
        with client.session_transaction() as sesion:
            assert sesion["user_id"] == 1

    def test_atacante_sin_token_no_pasa_si_cloudflare_funciona(self, client, captcha_activo, cloudflare, login_falso):
        cloudflare(VALIDO)
        for _ in range(10):
            respuesta = client.post("/auth/do_login", json=LOGIN)
            assert respuesta.status_code == 400
            assert respuesta.get_json()["captcha"] == "required"

    def test_en_modo_degradado_hay_limite_por_ip(self, client, captcha_activo, cloudflare, login_falso):
        cloudflare(requests.ConnectionError("caido"), sonda=requests.ConnectionError("caido"))
        limite = turnstile_service.DEGRADED_PER_IP[0]
        for _ in range(limite):
            assert client.post("/auth/do_login", json=LOGIN).status_code == 200
        respuesta = client.post("/auth/do_login", json=LOGIN)
        assert respuesta.status_code == 429
        assert respuesta.get_json()["captcha"] == "limited"

    def test_con_captcha_desactivado_el_login_no_lo_pide(self, client, monkeypatch, cloudflare, login_falso):
        monkeypatch.setattr(config, "TURNSTILE_ENABLED", False)
        llamadas = cloudflare({"success": False})
        respuesta = client.post("/auth/do_login", json=LOGIN)
        assert respuesta.status_code == 200
        assert llamadas == []

    def test_la_politica_de_seguridad_permite_el_widget(self, client):
        csp = client.get("/auth/login").headers["Content-Security-Policy"]
        assert "https://challenges.cloudflare.com" in csp.split("script-src ")[1].split(";")[0]
        assert "frame-src https://challenges.cloudflare.com" in csp

    def test_la_pagina_de_login_tiene_el_contenedor_del_captcha(self, client):
        html = client.get("/auth/login").get_data(as_text=True)
        assert 'id="loginCaptcha"' in html
