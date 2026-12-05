from datetime import date, datetime
from decimal import Decimal

import pytest

from bondx.analytics.cashflows import CashFlow
from bondx.analytics.pricing import calculate_dirty_price
from bondx.analytics.ytm import calculate_ytm
from bondx.conventions.day_count import DayCountConvention


@pytest.fixture
def sample_cashflows():
    return (
        CashFlow(
            accrual_start=date(2026, 1, 1),
            accrual_end=date(2026, 7, 1),
            payment_date=date(2026, 7, 1),
            year_fraction=Decimal("0.4958904109589041095890410959"),
            coupon_amount=Decimal("400.00"),
            principal_amount=Decimal("0"),
        ),
        CashFlow(
            accrual_start=date(2026, 7, 1),
            accrual_end=date(2027, 1, 1),
            payment_date=date(2027, 1, 1),
            year_fraction=Decimal("0.5041095890410958904109589041"),
            coupon_amount=Decimal("400.00"),
            principal_amount=Decimal("10000.00"),
        ),
    )


def test_ytm_recovers_known_yield(sample_cashflows):
    known_yield = Decimal("0.08")

    market_price = calculate_dirty_price(
        sample_cashflows,
        date(2026, 1, 1),
        known_yield,
        2,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    calculated_yield = calculate_ytm(
        sample_cashflows,
        date(2026, 1, 1),
        market_price,
        2,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    assert abs(calculated_yield - known_yield) < Decimal("0.000001")


def test_higher_market_price_produces_lower_ytm(sample_cashflows):
    settlement = date(2026, 1, 1)

    base_price = calculate_dirty_price(
        sample_cashflows,
        settlement,
        Decimal("0.08"),
        2,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    higher_price = base_price + Decimal("100")

    base_ytm = calculate_ytm(
        sample_cashflows, settlement, base_price, 2,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    higher_price_ytm = calculate_ytm(
        sample_cashflows, settlement, higher_price, 2,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    assert higher_price_ytm < base_ytm


def test_ytm_supports_negative_yield(sample_cashflows):
    known_yield = Decimal("-0.01")

    market_price = calculate_dirty_price(
        sample_cashflows,
        date(2026, 1, 1),
        known_yield,
        2,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    calculated_yield = calculate_ytm(
        sample_cashflows,
        date(2026, 1, 1),
        market_price,
        2,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    assert abs(calculated_yield - known_yield) < Decimal("0.000001")


@pytest.mark.parametrize(
    "invalid_price",
    [
        Decimal("0"),
        Decimal("-100"),
        Decimal("NaN"),
        Decimal("Infinity"),
    ],
)
def test_ytm_rejects_invalid_market_price(sample_cashflows, invalid_price):
    with pytest.raises(ValueError):
        calculate_ytm(
            sample_cashflows,
            date(2026, 1, 1),
            invalid_price,
            2,
            DayCountConvention.ACTUAL_365_FIXED,
        )


def test_ytm_rejects_float_market_price(sample_cashflows):
    with pytest.raises(TypeError):
        calculate_ytm(
            sample_cashflows,
            date(2026, 1, 1),
            10000.0,
            2,
            DayCountConvention.ACTUAL_365_FIXED,
        )


def test_ytm_rejects_invalid_tolerance(sample_cashflows):
    with pytest.raises(ValueError):
        calculate_ytm(
            sample_cashflows,
            date(2026, 1, 1),
            Decimal("10000"),
            2,
            DayCountConvention.ACTUAL_365_FIXED,
            tolerance=Decimal("0"),
        )


def test_ytm_rejects_invalid_iteration_limit(sample_cashflows):
    with pytest.raises(ValueError):
        calculate_ytm(
            sample_cashflows,
            date(2026, 1, 1),
            Decimal("10000"),
            2,
            DayCountConvention.ACTUAL_365_FIXED,
            max_iterations=0,
        )


def test_ytm_rejects_unsupported_frequency(sample_cashflows):
    with pytest.raises(ValueError):
        calculate_ytm(
            sample_cashflows,
            date(2026, 1, 1),
            Decimal("10000"),
            5,
            DayCountConvention.ACTUAL_365_FIXED,
        )

def test_ytm_rejects_datetime_settlement(sample_cashflows):
    with pytest.raises(TypeError, match="settlement_date must be a date"):
        calculate_ytm(
            sample_cashflows,
            datetime(2026, 1, 1, 12, 0),
            Decimal("10000"),
            2,
            DayCountConvention.ACTUAL_365_FIXED,
        )