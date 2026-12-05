
"""Accrued interest calculations for fixed-rate bonds."""

from datetime import date
from decimal import Decimal

from bondx.analytics.cashflows import CashFlow
from bondx.conventions.day_count import (
    DayCountConvention,
    year_fraction,
)


def calculate_accrued_interest(
    cashflow: CashFlow,
    settlement_date: date,
    convention: DayCountConvention,
) -> Decimal:
    """Calculate accrued coupon interest for a settlement date.

    The settlement date must fall within the cash flow's
    accrual period, including either boundary.

    This calculation excludes ex-coupon adjustments.
    """

    if not isinstance(cashflow, CashFlow):
        raise TypeError("cashflow must be a CashFlow instance")

    if not isinstance(settlement_date, date):
        raise TypeError("settlement_date must be a date")

    if not isinstance(convention, DayCountConvention):
        raise TypeError("convention must be a DayCountConvention")

    if not (
        cashflow.accrual_start
        <= settlement_date
        <= cashflow.accrual_end
    ):
        raise ValueError(
            "settlement_date must fall within the cash flow accrual period"
        )

    if settlement_date == cashflow.accrual_start:
        return Decimal("0")
    if settlement_date == cashflow.accrual_end:
        return cashflow.coupon_amount

    elapsed_fraction = year_fraction(
        cashflow.accrual_start,
        settlement_date,
        convention,
    )

    accrued_interest = (
        cashflow.coupon_amount
        * elapsed_fraction
        / cashflow.year_fraction
    )

    return accrued_interest
