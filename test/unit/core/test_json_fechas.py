from datetime import date, datetime, time, timedelta
from decimal import Decimal

import pytest
from flask import jsonify

from app import app as flask_app


@pytest.fixture
def cuerpo():
    def _serializar(valor):
        with flask_app.test_request_context("/"):
            return jsonify({"v": valor}).get_json()["v"]
    return _serializar


class TestSerializacionDeFechas:

    def test_datetime_se_envia_en_hora_local_sin_zona(self, cuerpo):
        assert cuerpo(datetime(2026, 11, 17, 10, 30, 5, 123456)) == "2026-11-17T10:30:05"

    def test_no_se_usa_el_formato_gmt(self, cuerpo):
        assert "GMT" not in cuerpo(datetime(2026, 11, 17, 10, 30))

    def test_fecha_sin_hora(self, cuerpo):
        assert cuerpo(date(2026, 11, 17)) == "2026-11-17"

    def test_hora(self, cuerpo):
        assert cuerpo(time(8, 5, 9)) == "08:05:09"

    @pytest.mark.parametrize("valor, esperado", [
        (timedelta(hours=8, minutes=5, seconds=9), "08:05:09"),
        (timedelta(hours=27), "27:00:00"),
        (timedelta(minutes=-90), "-01:30:00"),
    ])
    def test_intervalo_de_mysql(self, cuerpo, valor, esperado):
        assert cuerpo(valor) == esperado

    def test_decimal_conserva_su_representacion(self, cuerpo):
        assert cuerpo(Decimal("89.50")) == "89.50"
