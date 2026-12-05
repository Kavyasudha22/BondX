
from datetime import date
from decimal import Decimal

import pytest
from bondx.analytics.pricing import calculate_bond_valuation

from bondx.analytics.cashflows import generate_coupon_cashflows
from bondx.analytics.pricing import calculate_dirty_price
from bondx.conventions.day_count import DayCountConvention
from bondx.core.models import BondTerms


@pytest.fixture
def sample_bond():
    return BondTerms(
        face_value=Decimal("1000"),
        annual_coupon_rate=Decimal("0.06"),
        issue_date=date(2025, 1, 1),
        maturity_date=date(2030, 1, 1),
        coupon_frequency_per_year=2,
    )


@pytest.fixture
def sample_cashflows(sample_bond):
    return generate_coupon_cashflows(
        bond=sample_bond,
        convention=DayCountConvention.ACTUAL_365_FIXED,
    )


@pytest.mark.parametrize(
    "lower_yield, higher_yield",
    [
        (Decimal("0.02"), Decimal("0.04")),
        (Decimal("0.04"), Decimal("0.06")),
        (Decimal("0.06"), Decimal("0.08")),
        (Decimal("0.08"), Decimal("0.10")),
    ],
)
def test_higher_yield_produces_lower_dirty_price(
    sample_cashflows,
    lower_yield,
    higher_yield,
):
    settlement_date = date(2025, 1, 1)

    lower_yield_price = calculate_dirty_price(
        cashflows=sample_cashflows,
        settlement_date=settlement_date,
        annual_yield=lower_yield,
        frequency=2,
        convention=DayCountConvention.ACTUAL_365_FIXED,
    )

    higher_yield_price = calculate_dirty_price(
        cashflows=sample_cashflows,
        settlement_date=settlement_date,
        annual_yield=higher_yield,
        frequency=2,
        convention=DayCountConvention.ACTUAL_365_FIXED,
    )

    assert lower_yield_price > higher_yield_price

def test_dirty_price_equals_clean_price_plus_accrued_interest(
    sample_cashflows,
):
    valuation = calculate_bond_valuation(
        cashflows=sample_cashflows,
        settlement_date=date(2027, 4, 1),
        annual_yield=Decimal("0.05"),
        frequency=2,
        convention=DayCountConvention.ACTUAL_365_FIXED,
    )

    assert valuation.dirty_price == (
        valuation.clean_price + valuation.accrued_interest
    )


def test_principal_is_paid_exactly_once_at_maturity(
    sample_bond,
    sample_cashflows,
):
    principal_payments = [
        cashflow
        for cashflow in sample_cashflows
        if cashflow.principal_amount > Decimal("0")
    ]

    assert len(principal_payments) == 1

    assert principal_payments[0].principal_amount == (
        sample_bond.face_value
    )

    assert principal_payments[0].accrual_end == (
        sample_bond.maturity_date
    )

    assert principal_payments[0].payment_date == (
        sample_bond.maturity_date
    )

    assert sum(
        (cashflow.principal_amount for cashflow in sample_cashflows),
        Decimal("0"),
    ) == sample_bond.face_value


def test_coupon_accrual_periods_are_contiguous(sample_cashflows):
    assert len(sample_cashflows) > 0

    for current, following in zip(
        sample_cashflows,
        sample_cashflows[1:],
    ):
        assert current.accrual_end == following.accrual_start



def test_identical_inputs_produce_identical_prices(sample_cashflows):
    inputs = {
        "cashflows": sample_cashflows,
        "settlement_date": date(2027, 4, 1),
        "annual_yield": Decimal("0.05"),
        "frequency": 2,
        "convention": DayCountConvention.ACTUAL_365_FIXED,
    }

    first_price = calculate_dirty_price(**inputs)
    second_price = calculate_dirty_price(**inputs)
    third_price = calculate_dirty_price(**inputs)

    assert first_price == second_price
    assert second_price == third_price
    assert isinstance(first_price, Decimal)
