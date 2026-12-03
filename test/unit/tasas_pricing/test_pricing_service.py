from decimal import Decimal

import pytest

from config import config
from model import pricing_service
from model.pricing_service import Pricing, factor_for


@pytest.fixture(autouse=True)
def sin_margen(monkeypatch):
    monkeypatch.setattr(config, "USDT_MARKUP_PERCENT", "0", raising=False)
    pricing_service.clear_cache()
    yield
    pricing_service.clear_cache()


def test_ejemplo_de_distrit_con_margen_20(monkeypatch):
    monkeypatch.setattr(config, "USDT_MARKUP_PERCENT", "20", raising=False)
    precios = Pricing(800, 1000)
    assert precios.factor == Decimal("1.5")
    assert precios.store_price("20.00") == Decimal("30.00")
    assert precios.bolivares(precios.store_price("20.00")) == Decimal("24000.00")


def test_columna_precio_bcv_del_excel_sin_margen():
    precios = Pricing("484.74", "635")
    tienda = precios.store_price("35")
    assert tienda == Decimal("45.85")
    assert precios.bolivares(tienda) == Decimal("22225.33")


@pytest.mark.parametrize("bcv,usdt", [(0, 635), (484.74, 0), (None, None), ("abc", 635)])
def test_sin_alguna_tasa_se_muestra_el_precio_base(bcv, usdt):
    precios = Pricing(bcv, usdt)
    assert precios.factor == Decimal("1")
    assert precios.adjusted is False
    assert precios.store_price("35") == Decimal("35.00")


def test_sin_bcv_no_hay_bolivares():
    assert Pricing(None, 635).bolivares(Decimal("10")) is None


def test_el_margen_tiene_tope():
    assert factor_for(100, 100, markup=0) == Decimal("1")
    assert pricing_service.markup_percent() == Decimal("0")


def test_el_resumen_publico_expone_el_factor():
    resumen = pricing_service.pricing_summary(484.74, 635)
    assert resumen["adjusted"] is True
    assert Decimal(resumen["factor"]).quantize(Decimal("0.0001")) == Decimal("1.3100")
    assert resumen["markup_percent"] == "0.00"


def test_las_tasas_se_guardan_en_cache(mocker):
    vivas = mocker.patch.object(pricing_service, "fetch_live_rates", return_value={
        "bcv": {"usd": 484.74, "eur": 0, "error": None}, "binance": {"usdt_ves": 635, "error": None}})
    datos, en_cache = pricing_service.current_rates()
    assert en_cache is False
    assert datos["pricing"]["adjusted"] is True
    _, en_cache = pricing_service.current_rates()
    assert en_cache is True
    assert vivas.call_count == 1
    assert pricing_service.current_pricing().store_price("35") == Decimal("45.85")


def test_sin_tasas_vivas_usa_las_guardadas(mocker):
    mocker.patch.object(pricing_service, "fetch_live_rates", return_value={
        "bcv": {"usd": 0, "eur": 0, "error": "x"}, "binance": {"usdt_ves": 0, "error": "x"}})
    mocker.patch.object(pricing_service, "_stored_rate", side_effect=lambda tipo: Decimal("484.74") if tipo == "bcv" else Decimal("635"))
    assert pricing_service.current_pricing().store_price("35") == Decimal("45.85")
