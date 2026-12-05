
"""Yield-to-maturity calculation using deterministic bisection."""

from datetime import date
from decimal import Decimal, localcontext

from bondx.analytics.cashflows import CashFlow
from bondx.analytics.pricing import calculate_dirty_price
from bondx.conventions.day_count import DayCountConvention


def calculate_ytm(
    cashflows: tuple[CashFlow, ...],
    settlement_date: date,
    market_dirty_price: Decimal,
    frequency: int,
    convention: DayCountConvention,
    tolerance: Decimal = Decimal("0.00000001"),
    max_iterations: int = 200,
) -> Decimal:
    """Calculate annual nominal YTM using periodic compounding."""

    if not isinstance(market_dirty_price, Decimal):
        raise TypeError("market_dirty_price must be a Decimal")

    if not market_dirty_price.is_finite() or market_dirty_price <= 0:
        raise ValueError("market_dirty_price must be finite and positive")

    if not isinstance(tolerance, Decimal):
        raise TypeError("tolerance must be a Decimal")

    if not tolerance.is_finite() or tolerance <= 0:
        raise ValueError("tolerance must be finite and positive")

    if (
        not isinstance(max_iterations, int)
        or isinstance(max_iterations, bool)
        or max_iterations <= 0
    ):
        raise ValueError("max_iterations must be a positive integer")

    if not isinstance(frequency, int) or isinstance(frequency, bool):
        raise TypeError("frequency must be an integer")

    if frequency not in {1, 2, 3, 4, 6, 12}:
        raise ValueError("Unsupported coupon frequency")

    if not isinstance(convention, DayCountConvention):
        raise TypeError("convention must be a DayCountConvention")

    if not isinstance(cashflows, tuple) or not cashflows:
        raise ValueError("cashflows must be a non-empty tuple")

    if not all(isinstance(cf, CashFlow) for cf in cashflows):
        raise TypeError("Every item must be a CashFlow instance")

    if not isinstance(settlement_date, date):
        raise TypeError("settlement_date must be a date")

    future_cashflows = tuple(
        cf for cf in cashflows
        if cf.payment_date > settlement_date
    )

    if not future_cashflows:
        raise ValueError("No future cash flows remain after settlement")

    if any(cf.total_amount <= 0 for cf in future_cashflows):
        raise ValueError("Future cash flows must have positive amounts")

    with localcontext() as context:
        context.prec = 40

        # Establish a valid lower yield bound.
        lower = Decimal(-frequency) + Decimal("0.000000000001")

        # Start with a 100% annual yield as the upper bound.
        upper = Decimal("1.0")

        def price_at(yield_rate: Decimal) -> Decimal:
            return calculate_dirty_price(
                cashflows=future_cashflows,
                settlement_date=settlement_date,
                annual_yield=yield_rate,
                frequency=frequency,
                convention=convention,
            )

        lower_price = price_at(lower)

        if lower_price < market_dirty_price:
            raise ValueError("Unable to establish a lower yield bracket")

        upper_price = price_at(upper)

        # Expand the upper bound until its price is below market price.
        while upper_price > market_dirty_price:
            upper *= Decimal("2")

            if upper > Decimal("1000000"):
                raise ValueError("Unable to establish an upper yield bracket")

            upper_price = price_at(upper)

        # Bisection: bond price decreases as yield increases.
        for _ in range(max_iterations):
            midpoint = (lower + upper) / Decimal("2")
            midpoint_price = price_at(midpoint)

            if abs(midpoint_price - market_dirty_price) <= tolerance:
                return +midpoint

            if midpoint_price > market_dirty_price:
                lower = midpoint
            else:
                upper = midpoint

            if abs(upper - lower) <= tolerance:
                return +(lower + upper) / Decimal("2")

        raise ArithmeticError(
            "YTM calculation did not converge within max_iterations"
        )
