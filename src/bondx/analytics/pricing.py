
"""Bond valuation using periodic yield compounding."""

from datetime import date
from decimal import Decimal, localcontext
from dataclasses import dataclass
from bondx.analytics.cashflows import CashFlow
from bondx.analytics.accrued_interest import calculate_accrued_interest
from bondx.conventions.day_count import (
    DayCountConvention,
    year_fraction,
)


@dataclass(frozen=True)
class BondValuation:
    """Results of a bond valuation."""

    dirty_price: Decimal
    accrued_interest: Decimal
    clean_price: Decimal


def calculate_dirty_price(
    cashflows: tuple[CashFlow, ...],
    settlement_date: date,
    annual_yield: Decimal,
    frequency: int,
    convention: DayCountConvention,
) -> Decimal:
    """Calculate the present value of future bond cash flows.

    Yield is an annual nominal rate with periodic compounding.
    Cash flows paid on or before settlement are excluded.
    """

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

    periodic_rate = annual_yield / Decimal(frequency)
    discount_base = Decimal("1") + periodic_rate

    with localcontext() as context:
        context.prec = 28
        dirty_price = Decimal("0")

        for cashflow in future_cashflows:
            time_to_payment = year_fraction(
                settlement_date,
                cashflow.payment_date,
                convention,
            )

            if time_to_payment <= Decimal("0"):
                raise ValueError("Future payment must have positive year fraction")

            exponent = (
                -Decimal(frequency) * time_to_payment
            )

            discount_factor = discount_base ** exponent

            dirty_price += (
                cashflow.total_amount * discount_factor
            )

        return +dirty_price


def calculate_clean_price(
    dirty_price: Decimal,
    accrued_interest: Decimal,
) -> Decimal:
    """Calculate clean price by subtracting accrued interest."""

    if not isinstance(dirty_price, Decimal):
        raise TypeError("dirty_price must be a Decimal")

    if not isinstance(accrued_interest, Decimal):
        raise TypeError("accrued_interest must be a Decimal")

    if not dirty_price.is_finite():
        raise ValueError("dirty_price must be finite")

    if not accrued_interest.is_finite():
        raise ValueError("accrued_interest must be finite")

    if accrued_interest < Decimal("0"):
        raise ValueError("accrued_interest cannot be negative")

    return dirty_price - accrued_interest



def calculate_bond_valuation(
    cashflows: tuple[CashFlow, ...],
    settlement_date: date,
    annual_yield: Decimal,
    frequency: int,
    convention: DayCountConvention,
) -> BondValuation:
    """Calculate dirty price, accrued interest, and clean price."""

    if not isinstance(cashflows, tuple) or not cashflows:
        raise ValueError("cashflows must be a non-empty tuple")

    if not all(isinstance(cf, CashFlow) for cf in cashflows):
        raise TypeError("Every item must be a CashFlow instance")

    if not isinstance(settlement_date, date):
        raise TypeError("settlement_date must be a date")

    # Select the coupon period containing settlement.
    # The end date is exclusive because accrued interest resets
    # at the beginning of the next coupon period.
    current_cashflow = next(
        (
            cf for cf in cashflows
            if cf.accrual_start <= settlement_date < cf.accrual_end
        ),
        None,
    )

    if current_cashflow is None:
        raise ValueError(
            "Settlement date must fall within a coupon accrual period"
        )

    accrued_interest = calculate_accrued_interest(
        current_cashflow,
        settlement_date,
        convention,
    )

    dirty_price = calculate_dirty_price(
        cashflows,
        settlement_date,
        annual_yield,
        frequency,
        convention,
    )

    clean_price = calculate_clean_price(
        dirty_price,
        accrued_interest,
    )

    return BondValuation(
        dirty_price=dirty_price,
        accrued_interest=accrued_interest,
        clean_price=clean_price,
    )
