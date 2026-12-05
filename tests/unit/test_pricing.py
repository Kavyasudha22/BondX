from datetime import date, datetime
from decimal import Decimal

import pytest

from bondx.analytics.cashflows import CashFlow
from bondx.analytics.pricing import calculate_dirty_price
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


def price(cashflows, settlement, annual_yield):
    return calculate_dirty_price(
        cashflows=cashflows,
        settlement_date=settlement,
        annual_yield=Decimal(annual_yield),
        frequency=2,
        convention=DayCountConvention.ACTUAL_365_FIXED,
    )


def test_dirty_price_is_positive_at_positive_yield(sample_cashflows):
    result = price(sample_cashflows, date(2026, 1, 1), "0.08")

    assert result > Decimal("0")


def test_dirty_price_equals_future_cashflows_at_zero_yield(sample_cashflows):
    result = price(sample_cashflows, date(2026, 1, 1), "0")

    expected = Decimal("400") + Decimal("10400")

    assert result == expected


def test_higher_yield_produces_lower_bond_price(sample_cashflows):
    low_yield_price = price(
        sample_cashflows, date(2026, 1, 1), "0.04"
    )
    high_yield_price = price(
        sample_cashflows, date(2026, 1, 1), "0.10"
    )

    assert high_yield_price < low_yield_price


def test_cashflows_on_settlement_date_are_excluded(sample_cashflows):
    result = price(
        sample_cashflows,
        date(2026, 7, 1),
        "0.08",
    )

    assert result > Decimal("0")
    assert result < Decimal("10400")


def test_no_future_cashflows_raises_error(sample_cashflows):
    with pytest.raises(ValueError):
        price(
            sample_cashflows,
            date(2027, 1, 1),
            "0.08",
        )


def test_negative_yield_above_lower_limit_is_supported(sample_cashflows):
    result = price(
        sample_cashflows,
        date(2026, 1, 1),
        "-0.01",
    )

    assert result > Decimal("0")


def test_yield_at_invalid_lower_limit_is_rejected(sample_cashflows):
    with pytest.raises(ValueError):
        price(
            sample_cashflows,
            date(2026, 1, 1),
            "-2.00",
        )


def test_float_yield_is_rejected(sample_cashflows):
    with pytest.raises(TypeError):
        calculate_dirty_price(
            cashflows=sample_cashflows,
            settlement_date=date(2026, 1, 1),
            annual_yield=0.08,
            frequency=2,
            convention=DayCountConvention.ACTUAL_365_FIXED,
        )


def test_invalid_frequency_is_rejected(sample_cashflows):
    with pytest.raises(ValueError):
        calculate_dirty_price(
            cashflows=sample_cashflows,
            settlement_date=date(2026, 1, 1),
            annual_yield=Decimal("0.08"),
            frequency=5,
            convention=DayCountConvention.ACTUAL_365_FIXED,
        )



from bondx.analytics.pricing import calculate_clean_price


def test_clean_price_subtracts_accrued_interest():
    result = calculate_clean_price(
        Decimal("10250.00"),
        Decimal("150.00"),
    )

    assert result == Decimal("10100.00")


def test_clean_price_equals_dirty_price_when_accrued_is_zero():
    result = calculate_clean_price(
        Decimal("10250.00"),
        Decimal("0"),
    )

    assert result == Decimal("10250.00")


def test_clean_price_supports_decimal_precision():
    result = calculate_clean_price(
        Decimal("100.123456"),
        Decimal("0.023456"),
    )

    assert result == Decimal("100.100000")


def test_clean_price_rejects_float_dirty_price():
    with pytest.raises(TypeError):
        calculate_clean_price(
            10250.00,
            Decimal("150.00"),
        )


def test_clean_price_rejects_negative_accrued_interest():
    with pytest.raises(ValueError):
        calculate_clean_price(
            Decimal("10250.00"),
            Decimal("-10.00"),
        )


def test_clean_price_rejects_non_finite_values():
    with pytest.raises(ValueError):
        calculate_clean_price(
            Decimal("NaN"),
            Decimal("100.00"),
        )

def test_dirty_price_rejects_datetime_settlement(sample_cashflows):
    with pytest.raises(TypeError, match="settlement_date must be a date"):
        calculate_dirty_price(
            cashflows=sample_cashflows,
            settlement_date=datetime(2026, 4, 1, 12, 0),
            annual_yield=Decimal("0.08"),
            frequency=2,
            convention=DayCountConvention.ACTUAL_365_FIXED,
        )