from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from bondx.core.models import BondTerms
from bondx.conventions.schedule import(
    StubType,
    DateGenerationRule,
    generate_schedule,
) 
from bondx.conventions.day_count import (
    DayCountConvention,
    year_fraction,
)
from bondx.conventions.calendars import (
    HolidayCalendar,
    adjust_payment_dates,
)

from bondx.conventions.schedule import (
    BusinessDayConvention,
)

@dataclass(frozen=True)
class CashFlow:
    """Represents a single contractual bond payment."""

    accrual_start: date
    accrual_end: date
    payment_date: date
    year_fraction: Decimal
    coupon_amount: Decimal
    principal_amount: Decimal

    def __post_init__(self) -> None:
        # Validate dates.
        for field_name in (
            "accrual_start",
            "accrual_end",
            "payment_date",
        ):
            value = getattr(self, field_name)
            if not isinstance(value, date):
                raise TypeError(f"{field_name} must be a date")

        if self.accrual_start >= self.accrual_end:
            raise ValueError(
                "accrual_start must be before accrual_end"
            )

        # Validate financial values.
        decimal_fields = (
            "year_fraction",
            "coupon_amount",
            "principal_amount",
        )

        for field_name in decimal_fields:
            value = getattr(self, field_name)

            if not isinstance(value, Decimal):
                raise TypeError(
                    f"{field_name} must be a Decimal"
                )

            if not value.is_finite():
                raise ValueError(
                    f"{field_name} must be finite"
                )

        if self.year_fraction <= Decimal("0"):
            raise ValueError("year_fraction must be positive")

        if self.coupon_amount < Decimal("0"):
            raise ValueError("coupon_amount cannot be negative")

        if self.principal_amount < Decimal("0"):
            raise ValueError("principal_amount cannot be negative")

    @property
    def total_amount(self) -> Decimal:
        """Return coupon plus principal repayment."""

        return self.coupon_amount + self.principal_amount


def generate_coupon_cashflows(
    bond: BondTerms,
    convention: DayCountConvention,
    stub_type: StubType = StubType.NONE,
    rule: DateGenerationRule = DateGenerationRule.FORWARD,
    first_coupon_date: date | None = None,
    penultimate_coupon_date: date | None = None,
    end_of_month: bool = False,
    calendar: HolidayCalendar | None = None,
    payment_convention: BusinessDayConvention = BusinessDayConvention.UNADJUSTED,
) -> tuple[CashFlow, ...]:
    """
    Generate regular coupon cash flows for a fixed-rate bond.

    Principal is repaid together with the final coupon.

    Payment dates are initially unadjusted contractual
    accrual-end dates. Business-day adjustment will be
    integrated in a later step.
    """

    if not isinstance(bond, BondTerms):
        raise TypeError("bond must be a BondTerms instance")

    if not isinstance(convention, DayCountConvention):
        raise TypeError(
            "convention must be a DayCountConvention"
        )

    schedule = generate_schedule(
        start_date=bond.issue_date,
        maturity_date=bond.maturity_date,
        frequency=bond.coupon_frequency_per_year,
        stub_type=stub_type,
        rule=rule,
        first_coupon_date=first_coupon_date,
        penultimate_coupon_date=penultimate_coupon_date,
        end_of_month=end_of_month,
    )

    if not isinstance(payment_convention, BusinessDayConvention):
        raise TypeError(
            "payment_convention must be a BusinessDayConvention"
        )

    if calendar is not None and not isinstance(calendar, HolidayCalendar):
        raise TypeError("calendar must be a HolidayCalendar")

    if (
        payment_convention != BusinessDayConvention.UNADJUSTED
        and calendar is None
    ):
        raise ValueError(
            "A calendar is required for business-day adjustment"
        )

    contractual_payment_dates = tuple(schedule[1:])

    if calendar is None:
        adjusted_payment_dates = contractual_payment_dates
    else:
        adjusted_payment_dates = adjust_payment_dates(
            contractual_payment_dates,
            payment_convention.value,
            calendar,
        )

    cashflows = []

    for start_date, end_date, payment_date in zip(
        schedule,
        schedule[1:],
        adjusted_payment_dates,
    ):
        fraction = year_fraction(
            start_date,
            end_date,
            convention,
        )

        coupon_amount = (
            bond.face_value
            * bond.annual_coupon_rate
            * fraction
        )

        principal_amount = (
            bond.face_value
            if end_date == bond.maturity_date
            else Decimal("0")
        )

        cashflow = CashFlow(
            accrual_start=start_date,
            accrual_end=end_date,
            payment_date=payment_date,
            year_fraction=fraction,
            coupon_amount=coupon_amount,
            principal_amount=principal_amount,
        )

        cashflows.append(cashflow)

    return tuple(cashflows)

