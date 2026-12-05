
from datetime import date
from decimal import Decimal

import pytest

from bondx.market_data.models import MarketQuote


def create_quote(**overrides):
    values = {
        "instrument_id": "BOND-001",
        "observation_date": date(2026, 1, 15),
        "clean_price": Decimal("98.75"),
        "annual_yield": Decimal("0.0525"),
        "trading_volume": 1000,
    }
    values.update(overrides)
    return MarketQuote(**values)


def test_valid_market_quote():
    quote = create_quote()

    assert quote.instrument_id == "BOND-001"
    assert quote.clean_price == Decimal("98.75")
    assert quote.trading_volume == 1000


def test_market_quote_is_immutable():
    quote = create_quote()

    with pytest.raises(AttributeError):
        quote.clean_price = Decimal("99.00")


@pytest.mark.parametrize(
    "instrument_id",
    ["", "   "],
)
def test_rejects_empty_instrument_id(instrument_id):
    with pytest.raises(ValueError):
        create_quote(instrument_id=instrument_id)


@pytest.mark.parametrize(
    "clean_price",
    [
        Decimal("0"),
        Decimal("-1"),
        Decimal("NaN"),
        Decimal("Infinity"),
    ],
)
def test_rejects_invalid_clean_price(clean_price):
    with pytest.raises(ValueError):
        create_quote(clean_price=clean_price)


@pytest.mark.parametrize(
    "annual_yield",
    [
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
    ],
)
def test_rejects_non_finite_yield(annual_yield):
    with pytest.raises(ValueError):
        create_quote(annual_yield=annual_yield)


@pytest.mark.parametrize("trading_volume", [-1, -100])
def test_rejects_negative_trading_volume(trading_volume):
    with pytest.raises(ValueError):
        create_quote(trading_volume=trading_volume)


def test_rejects_float_clean_price():
    with pytest.raises(TypeError):
        create_quote(clean_price=98.75)


def test_rejects_boolean_trading_volume():
    with pytest.raises(TypeError):
        create_quote(trading_volume=True)
