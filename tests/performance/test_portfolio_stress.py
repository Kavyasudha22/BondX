
from datetime import date
from decimal import Decimal
from time import perf_counter

import pytest
import tracemalloc

from bondx.core.models import BondTerms
from bondx.conventions.day_count import DayCountConvention
from bondx.analytics.cashflows import generate_coupon_cashflows
from bondx.analytics.pricing import calculate_dirty_price


def create_portfolio(number_of_bonds):
    portfolio = []

    for index in range(number_of_bonds):
        frequency = [1, 2, 4, 6][index % 4]
        maturity_years = 2 + (index % 19)

        bond = BondTerms(
            face_value=Decimal("1000") + Decimal(index % 10) * Decimal("100"),
            annual_coupon_rate=Decimal("0.03") + Decimal(index % 8) / Decimal("100"),
            issue_date=date(2025, 1, 1),
            maturity_date=date(2025 + maturity_years, 1, 1),
            coupon_frequency_per_year=frequency,
        )

        cashflows = generate_coupon_cashflows(
            bond=bond,
            convention=DayCountConvention.ACTUAL_365_FIXED,
        )

        portfolio.append(
            (
                cashflows,
                date(2026, 1, 1),
                Decimal("0.025") + Decimal(index % 10) / Decimal("100"),
                frequency,
            )
        )

    return portfolio


@pytest.mark.parametrize(
    "portfolio_size",
    [100, 1000, 5000],
)
def test_diverse_portfolio_pricing_stress(portfolio_size):
    portfolio = create_portfolio(portfolio_size)

    start = perf_counter()

    prices = [
        calculate_dirty_price(
            cashflows=cashflows,
            settlement_date=settlement_date,
            annual_yield=annual_yield,
            frequency=frequency,
            convention=DayCountConvention.ACTUAL_365_FIXED,
        )
        for (
            cashflows,
            settlement_date,
            annual_yield,
            frequency,
        ) in portfolio
    ]

    elapsed = perf_counter() - start
    throughput = portfolio_size / elapsed

    assert len(prices) == portfolio_size
    assert all(price.is_finite() and price > 0 for price in prices)

    print(f"\nPortfolio size: {portfolio_size}")
    print(f"Pricing time: {elapsed:.6f} seconds")
    print(f"Throughput: {throughput:.2f} bonds/second")
    print(f"Average time per bond: {elapsed / portfolio_size:.8f} seconds")


def test_portfolio_pricing_memory_usage():
    portfolio_size = 5000
    portfolio = create_portfolio(portfolio_size)

    tracemalloc.start()

    prices = [
        calculate_dirty_price(
            cashflows=cashflows,
            settlement_date=settlement_date,
            annual_yield=annual_yield,
            frequency=frequency,
            convention=DayCountConvention.ACTUAL_365_FIXED,
        )
        for (
            cashflows,
            settlement_date,
            annual_yield,
            frequency,
        ) in portfolio
    ]

    current_memory, peak_memory = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    peak_memory_mb = peak_memory / (1024 * 1024)
    current_memory_mb = current_memory / (1024 * 1024)

    assert len(prices) == portfolio_size
    assert all(price.is_finite() and price > 0 for price in prices)

    print(f"\nPortfolio size: {portfolio_size}")
    print(f"Current memory: {current_memory_mb:.3f} MB")
    print(f"Peak memory: {peak_memory_mb:.3f} MB")
