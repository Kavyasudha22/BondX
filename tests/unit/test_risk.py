from datetime import date, datetime
from decimal import Decimal

import pytest

from bondx.analytics.cashflows import CashFlow
from bondx.analytics.risk import (
    DurationMetrics,
    calculate_duration,
    calculate_convexity,
)
from bondx.conventions.day_count import DayCountConvention
from bondx.analytics.pricing import calculate_dirty_price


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


def calculate_sample_duration(cashflows, annual_yield="0.08"):
    return calculate_duration(
        cashflows=cashflows,
        settlement_date=date(2026, 1, 1),
        annual_yield=Decimal(annual_yield),
        frequency=2,
        convention=DayCountConvention.ACTUAL_365_FIXED,
    )


def test_duration_returns_duration_metrics(sample_cashflows):
    result = calculate_sample_duration(sample_cashflows)

    assert isinstance(result, DurationMetrics)


def test_macaulay_duration_is_positive(sample_cashflows):
    result = calculate_sample_duration(sample_cashflows)

    assert result.macaulay_duration > Decimal("0")


def test_modified_duration_is_positive(sample_cashflows):
    result = calculate_sample_duration(sample_cashflows)

    assert result.modified_duration > Decimal("0")


def test_modified_duration_is_less_than_macaulay_duration(
    sample_cashflows,
):
    result = calculate_sample_duration(sample_cashflows)

    assert (
        result.modified_duration
        < result.macaulay_duration
    )


def test_modified_duration_relationship(sample_cashflows):
    annual_yield = Decimal("0.08")
    frequency = Decimal("2")

    result = calculate_sample_duration(
        sample_cashflows,
        str(annual_yield),
    )

    expected = (
        result.macaulay_duration
        / (Decimal("1") + annual_yield / frequency)
    )

    assert abs(
        result.modified_duration - expected
    ) < Decimal("0.0000000001")


def test_higher_yield_reduces_duration(sample_cashflows):
    low_yield = calculate_sample_duration(
        sample_cashflows,
        "0.04",
    )

    high_yield = calculate_sample_duration(
        sample_cashflows,
        "0.10",
    )

    assert (
        high_yield.macaulay_duration
        < low_yield.macaulay_duration
    )


def test_invalid_yield_type_is_rejected(sample_cashflows):
    with pytest.raises(TypeError):
        calculate_duration(
            sample_cashflows,
            date(2026, 1, 1),
            0.08,
            2,
            DayCountConvention.ACTUAL_365_FIXED,
        )


def test_invalid_yield_boundary_is_rejected(sample_cashflows):
    with pytest.raises(ValueError):
        calculate_duration(
            sample_cashflows,
            date(2026, 1, 1),
            Decimal("-2"),
            2,
            DayCountConvention.ACTUAL_365_FIXED,
        )


def test_unsupported_frequency_is_rejected(sample_cashflows):
    with pytest.raises(ValueError):
        calculate_duration(
            sample_cashflows,
            date(2026, 1, 1),
            Decimal("0.08"),
            5,
            DayCountConvention.ACTUAL_365_FIXED,
        )


def test_no_future_cashflows_are_rejected(sample_cashflows):
    with pytest.raises(ValueError):
        calculate_duration(
            sample_cashflows,
            date(2027, 1, 1),
            Decimal("0.08"),
            2,
            DayCountConvention.ACTUAL_365_FIXED,
        )


def test_invalid_cashflow_items_are_rejected():
    with pytest.raises(TypeError):
        calculate_duration(
            ("invalid",),
            date(2026, 1, 1),
            Decimal("0.08"),
            2,
            DayCountConvention.ACTUAL_365_FIXED,
        )


def test_convexity_is_positive(sample_cashflows):
    result = calculate_convexity(
        sample_cashflows,
        date(2026, 1, 1),
        Decimal("0.08"),
        2,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    assert result > Decimal("0")


def test_convexity_is_finite(sample_cashflows):
    result = calculate_convexity(
        sample_cashflows,
        date(2026, 1, 1),
        Decimal("0.08"),
        2,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    assert result.is_finite()


def test_convexity_rejects_invalid_yield(sample_cashflows):
    with pytest.raises(ValueError):
        calculate_convexity(
            sample_cashflows,
            date(2026, 1, 1),
            Decimal("-2"),
            2,
            DayCountConvention.ACTUAL_365_FIXED,
        )


def test_convexity_rejects_unsupported_frequency(sample_cashflows):
    with pytest.raises(ValueError):
        calculate_convexity(
            sample_cashflows,
            date(2026, 1, 1),
            Decimal("0.08"),
            5,
            DayCountConvention.ACTUAL_365_FIXED,
        )


def test_convexity_rejects_no_future_cashflows(sample_cashflows):
    with pytest.raises(ValueError):
        calculate_convexity(
            sample_cashflows,
            date(2027, 1, 1),
            Decimal("0.08"),
            2,
            DayCountConvention.ACTUAL_365_FIXED,
        )


def test_modified_duration_matches_finite_difference(sample_cashflows):
    settlement = date(2026, 1, 1)
    yield_rate = Decimal("0.08")
    bump = Decimal("0.001")

    price_base = calculate_dirty_price(
        sample_cashflows,
        settlement,
        yield_rate,
        2,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    price_up = calculate_dirty_price(
        sample_cashflows,
        settlement,
        yield_rate + bump,
        2,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    price_down = calculate_dirty_price(
        sample_cashflows,
        settlement,
        yield_rate - bump,
        2,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    numerical_duration = -(
        (price_up - price_down)
        / (Decimal("2") * bump * price_base)
    )

    analytical_duration = calculate_duration(
        sample_cashflows,
        settlement,
        yield_rate,
        2,
        DayCountConvention.ACTUAL_365_FIXED,
    ).modified_duration

    assert abs(
        analytical_duration - numerical_duration
    ) < Decimal("0.0001")


def test_convexity_matches_finite_difference(sample_cashflows):
    settlement = date(2026, 1, 1)
    yield_rate = Decimal("0.08")
    bump = Decimal("0.001")

    price_base = calculate_dirty_price(
        sample_cashflows,
        settlement,
        yield_rate,
        2,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    price_up = calculate_dirty_price(
        sample_cashflows,
        settlement,
        yield_rate + bump,
        2,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    price_down = calculate_dirty_price(
        sample_cashflows,
        settlement,
        yield_rate - bump,
        2,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    numerical_convexity = (
        price_up - Decimal("2") * price_base + price_down
    ) / (bump ** 2 * price_base)

    analytical_convexity = calculate_convexity(
        sample_cashflows,
        settlement,
        yield_rate,
        2,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    assert abs(
        analytical_convexity - numerical_convexity
    ) < Decimal("0.0001")

def test_duration_rejects_datetime_settlement(sample_cashflows):
    with pytest.raises(TypeError, match="settlement_date must be a date"):
        calculate_duration(
            sample_cashflows,
            datetime(2026, 1, 1, 12, 0),
            Decimal("0.08"),
            2,
            DayCountConvention.ACTUAL_365_FIXED,
        )


def test_convexity_rejects_datetime_settlement(sample_cashflows):
    with pytest.raises(TypeError, match="settlement_date must be a date"):
        calculate_convexity(
            sample_cashflows,
            datetime(2026, 1, 1, 12, 0),
            Decimal("0.08"),
            2,
            DayCountConvention.ACTUAL_365_FIXED,
        )