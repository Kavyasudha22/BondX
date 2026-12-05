from datetime import date, datetime
from decimal import Decimal

import pytest

from bondx.analytics.cashflows import CashFlow
from bondx.analytics.accrued_interest import (
    calculate_accrued_interest,
)
from bondx.conventions.day_count import DayCountConvention


@pytest.fixture
def sample_cashflow():
    return CashFlow(
        accrual_start=date(2026, 1, 1),
        accrual_end=date(2026, 7, 1),
        payment_date=date(2026, 7, 1),
        year_fraction=Decimal("0.4958904109589041095890410959"),
        coupon_amount=Decimal("400.00"),
        principal_amount=Decimal("0"),
    )


def test_accrued_interest_is_zero_at_period_start(sample_cashflow):
    result = calculate_accrued_interest(
        sample_cashflow,
        date(2026, 1, 1),
        DayCountConvention.ACTUAL_365_FIXED,
    )

    assert result == Decimal("0")


def test_accrued_interest_is_positive_mid_period(sample_cashflow):
    result = calculate_accrued_interest(
        sample_cashflow,
        date(2026, 4, 1),
        DayCountConvention.ACTUAL_365_FIXED,
    )

    assert result > Decimal("0")
    assert result < sample_cashflow.coupon_amount


def test_accrued_interest_equals_coupon_at_period_end(sample_cashflow):
    result = calculate_accrued_interest(
        sample_cashflow,
        date(2026, 7, 1),
        DayCountConvention.ACTUAL_365_FIXED,
    )

    assert result == sample_cashflow.coupon_amount


def test_accrued_interest_rejects_date_before_period(sample_cashflow):
    with pytest.raises(ValueError):
        calculate_accrued_interest(
            sample_cashflow,
            date(2025, 12, 31),
            DayCountConvention.ACTUAL_365_FIXED,
        )


def test_accrued_interest_rejects_date_after_period(sample_cashflow):
    with pytest.raises(ValueError):
        calculate_accrued_interest(
            sample_cashflow,
            date(2026, 7, 2),
            DayCountConvention.ACTUAL_365_FIXED,
        )


def test_accrued_interest_rejects_invalid_cashflow():
    with pytest.raises(TypeError):
        calculate_accrued_interest(
            "invalid",
            date(2026, 4, 1),
            DayCountConvention.ACTUAL_365_FIXED,
        )


def test_accrued_interest_rejects_invalid_convention(sample_cashflow):
    with pytest.raises(TypeError):
        calculate_accrued_interest(
            sample_cashflow,
            date(2026, 4, 1),
            "ACTUAL_365_FIXED",
        )

def test_accrued_interest_rejects_datetime_settlement():
    cashflow = CashFlow(
        accrual_start=date(2026, 1, 1),
        accrual_end=date(2026, 7, 1),
        payment_date=date(2026, 7, 1),
        year_fraction=Decimal("0.4958904109589041095890410959"),
        coupon_amount=Decimal("400.00"),
        principal_amount=Decimal("0"),
    )

    with pytest.raises(TypeError, match="settlement_date must be a date"):
        calculate_accrued_interest(
            cashflow,
            datetime(2026, 4, 1, 12, 0),
            DayCountConvention.ACTUAL_365_FIXED,
        )