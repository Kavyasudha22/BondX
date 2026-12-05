from datetime import date, datetime
from decimal import Decimal

import pytest

from bondx.analytics.cashflows import CashFlow
from bondx.analytics.pricing import (
    BondValuation,
    calculate_bond_valuation,
)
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


def test_integrated_valuation_returns_all_three_prices(sample_cashflows):
    result = calculate_bond_valuation(
        cashflows=sample_cashflows,
        settlement_date=date(2026, 4, 1),
        annual_yield=Decimal("0.08"),
        frequency=2,
        convention=DayCountConvention.ACTUAL_365_FIXED,
    )

    assert isinstance(result, BondValuation)
    assert result.dirty_price > Decimal("0")
    assert result.accrued_interest > Decimal("0")
    assert result.clean_price > Decimal("0")


def test_clean_price_equals_dirty_price_minus_accrued_interest(
    sample_cashflows,
):
    result = calculate_bond_valuation(
        cashflows=sample_cashflows,
        settlement_date=date(2026, 4, 1),
        annual_yield=Decimal("0.08"),
        frequency=2,
        convention=DayCountConvention.ACTUAL_365_FIXED,
    )

    assert (
        result.clean_price
        == result.dirty_price - result.accrued_interest
    )


def test_accrued_interest_is_zero_at_coupon_boundary(sample_cashflows):
    result = calculate_bond_valuation(
        cashflows=sample_cashflows,
        settlement_date=date(2026, 7, 1),
        annual_yield=Decimal("0.08"),
        frequency=2,
        convention=DayCountConvention.ACTUAL_365_FIXED,
    )

    assert result.accrued_interest == Decimal("0")


def test_settlement_before_first_accrual_period_is_rejected(
    sample_cashflows,
):
    with pytest.raises(ValueError):
        calculate_bond_valuation(
            cashflows=sample_cashflows,
            settlement_date=date(2025, 12, 31),
            annual_yield=Decimal("0.08"),
            frequency=2,
            convention=DayCountConvention.ACTUAL_365_FIXED,
        )


def test_valuation_result_is_immutable(sample_cashflows):
    result = calculate_bond_valuation(
        cashflows=sample_cashflows,
        settlement_date=date(2026, 4, 1),
        annual_yield=Decimal("0.08"),
        frequency=2,
        convention=DayCountConvention.ACTUAL_365_FIXED,
    )

    with pytest.raises(AttributeError):
        result.clean_price = Decimal("100")

def test_valuation_rejects_datetime_settlement(sample_cashflows):
    with pytest.raises(TypeError, match="settlement_date must be a date"):
        calculate_bond_valuation(
            cashflows=sample_cashflows,
            settlement_date=datetime(2026, 4, 1, 12, 0),
            annual_yield=Decimal("0.08"),
            frequency=2,
            convention=DayCountConvention.ACTUAL_365_FIXED,
        )