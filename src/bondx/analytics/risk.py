
"""Bond interest-rate risk analytics."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, localcontext

from bondx.analytics.cashflows import CashFlow
from bondx.analytics.pricing import calculate_dirty_price
from bondx.conventions.day_count import (
    DayCountConvention,
    year_fraction,
)


@dataclass(frozen=True)
class DurationMetrics:
    """Macaulay and modified duration results."""

    macaulay_duration: Decimal
    modified_duration: Decimal


def calculate_duration(
    cashflows: tuple[CashFlow, ...],
    settlement_date: date,
    annual_yield: Decimal,
    frequency: int,
    convention: DayCountConvention,
) -> DurationMetrics:
    """Calculate Macaulay and modified duration in years."""

    if not isinstance(cashflows, tuple) or not cashflows:
        raise ValueError("cashflows must be a non-empty tuple")

    if not all(isinstance(cf, CashFlow) for cf in cashflows):
        raise TypeError("Every item must be a CashFlow instance")

    if not isinstance(settlement_date, date):
        raise TypeError("settlement_date must be a date")

    if not isinstance(annual_yield, Decimal):
        raise TypeError("annual_yield must be a Decimal")

    if not annual_yield.is_finite():
        raise ValueError("annual_yield must be finite")

    if not isinstance(frequency, int) or isinstance(frequency, bool):
        raise TypeError("frequency must be an integer")

    if frequency not in {1, 2, 3, 4, 6, 12}:
        raise ValueError("Unsupported coupon frequency")

    if annual_yield <= Decimal(-frequency):
        raise ValueError("Yield must be greater than -frequency")

    if not isinstance(convention, DayCountConvention):
        raise TypeError("convention must be a DayCountConvention")

    future_cashflows = tuple(
        cf for cf in cashflows
        if cf.payment_date > settlement_date
    )

    if not future_cashflows:
        raise ValueError("No future cash flows remain after settlement")

    with localcontext() as context:
        context.prec = 40

        dirty_price = calculate_dirty_price(
            future_cashflows,
            settlement_date,
            annual_yield,
            frequency,
            convention,
        )

        periodic_rate = annual_yield / Decimal(frequency)
        discount_base = Decimal("1") + periodic_rate

        weighted_time = Decimal("0")

        for cashflow in future_cashflows:
            time_to_payment = year_fraction(
                settlement_date,
                cashflow.payment_date,
                convention,
            )

            discount_factor = discount_base ** (
                -Decimal(frequency) * time_to_payment
            )

            present_value = (
                cashflow.total_amount * discount_factor
            )

            weighted_time += time_to_payment * present_value

        macaulay_duration = weighted_time / dirty_price
        modified_duration = macaulay_duration / discount_base

        return DurationMetrics(
            macaulay_duration=+macaulay_duration,
            modified_duration=+modified_duration,
        )



def calculate_convexity(
    cashflows: tuple[CashFlow, ...],
    settlement_date: date,
    annual_yield: Decimal,
    frequency: int,
    convention: DayCountConvention,
) -> Decimal:
    """Calculate annual-yield convexity under periodic compounding."""

    if not isinstance(cashflows, tuple) or not cashflows:
        raise ValueError("cashflows must be a non-empty tuple")

    if not all(isinstance(cf, CashFlow) for cf in cashflows):
        raise TypeError("Every item must be a CashFlow instance")

    if not isinstance(settlement_date, date):
        raise TypeError("settlement_date must be a date")

    if not isinstance(annual_yield, Decimal):
        raise TypeError("annual_yield must be a Decimal")

    if not annual_yield.is_finite():
        raise ValueError("annual_yield must be finite")

    if not isinstance(frequency, int) or isinstance(frequency, bool):
        raise TypeError("frequency must be an integer")

    if frequency not in {1, 2, 3, 4, 6, 12}:
        raise ValueError("Unsupported coupon frequency")

    if annual_yield <= Decimal(-frequency):
        raise ValueError("Yield must be greater than -frequency")

    if not isinstance(convention, DayCountConvention):
        raise TypeError("convention must be a DayCountConvention")

    future_cashflows = tuple(
        cf for cf in cashflows
        if cf.payment_date > settlement_date
    )

    if not future_cashflows:
        raise ValueError("No future cash flows remain after settlement")

    with localcontext() as context:
        context.prec = 40

        dirty_price = calculate_dirty_price(
            future_cashflows,
            settlement_date,
            annual_yield,
            frequency,
            convention,
        )

        periodic_rate = annual_yield / Decimal(frequency)
        discount_base = Decimal("1") + periodic_rate

        weighted_convexity = Decimal("0")

        for cashflow in future_cashflows:
            time_to_payment = year_fraction(
                settlement_date,
                cashflow.payment_date,
                convention,
            )

            exponent = Decimal(frequency) * time_to_payment

            discount_factor = discount_base ** (-exponent)

            present_value = (
                cashflow.total_amount * discount_factor
            )

            weighted_convexity += (
                present_value
                * time_to_payment
                * (
                    time_to_payment
                    + Decimal("1") / Decimal(frequency)
                )
                / (discount_base ** 2)
            )

        return +(weighted_convexity / dirty_price)
