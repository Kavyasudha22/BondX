
from datetime import date
from decimal import Decimal
from time import perf_counter

import pytest

from bondx.core.models import BondTerms
from bondx.conventions.day_count import DayCountConvention
from bondx.analytics.cashflows import generate_coupon_cashflows
from bondx.analytics.pricing import calculate_dirty_price


def create_sample_cashflows():
    bond = BondTerms(
        face_value=Decimal("1000"),
        annual_coupon_rate=Decimal("0.05"),
        issue_date=date(2025, 1, 1),
        maturity_date=date(2030, 1, 1),
        coupon_frequency_per_year=2,
    )

    return generate_coupon_cashflows(
        bond=bond,
        convention=DayCountConvention.ACTUAL_365_FIXED,
    )


@pytest.mark.parametrize(
    "number_of_bonds",
    [1, 100, 1000, 10000],
)
def test_pricing_throughput(number_of_bonds):
    cashflows = create_sample_cashflows()

    settlement_date = date(2026, 1, 1)
    annual_yield = Decimal("0.04")
    frequency = 2
    convention = DayCountConvention.ACTUAL_365_FIXED

    start = perf_counter()

    prices = [
        calculate_dirty_price(
            cashflows=cashflows,
            settlement_date=settlement_date,
            annual_yield=annual_yield,
            frequency=frequency,
            convention=convention,
        )
        for _ in range(number_of_bonds)
    ]

    elapsed = perf_counter() - start

    throughput = number_of_bonds / elapsed

    assert len(prices) == number_of_bonds
    assert all(price > 0 for price in prices)

    print(f"\nBonds priced: {number_of_bonds}")
    print(f"Total time: {elapsed:.6f} seconds")
    print(f"Throughput: {throughput:.2f} bonds/second")
    print(f"Average time: {elapsed / number_of_bonds:.8f} seconds/bond")
