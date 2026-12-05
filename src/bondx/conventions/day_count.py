
"""Day-count conventions used in bond interest calculations."""

from datetime import date
from decimal import Decimal
from enum import Enum


class DayCountConvention(str, Enum):
    ACTUAL_ACTUAL_ISDA = "actual_actual_isda"
    ACTUAL_360 = "actual_360"
    ACTUAL_365_FIXED = "actual_365_fixed"
    THIRTY_360_US = "30_360_us"


def _validate_dates(start_date: date, end_date: date) -> None:
    if not isinstance(start_date, date):
        raise TypeError("start_date must be a date")

    if not isinstance(end_date, date):
        raise TypeError("end_date must be a date")

    if start_date >= end_date:
        raise ValueError("start_date must be before end_date")


def _is_leap_year(year: int) -> bool:
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def actual_360(start_date: date, end_date: date) -> Decimal:
    """Actual number of days divided by 360."""

    _validate_dates(start_date, end_date)

    actual_days = (end_date - start_date).days

    return Decimal(actual_days) / Decimal(360)


def actual_365_fixed(start_date: date, end_date: date) -> Decimal:
    """Actual number of days divided by 365."""

    _validate_dates(start_date, end_date)

    actual_days = (end_date - start_date).days

    return Decimal(actual_days) / Decimal(365)


def actual_actual_isda(
    start_date: date,
    end_date: date,
) -> Decimal:
    """Calculate Actual/Actual ISDA year fraction.

    Each portion of the accrual period is divided by:
        365 for a normal calendar year
        366 for a leap calendar year
    """

    _validate_dates(start_date, end_date)

    total_fraction = Decimal("0")
    current_date = start_date

    while current_date < end_date:
        next_year = date(current_date.year + 1, 1, 1)
        segment_end = min(next_year, end_date)

        actual_days = (segment_end - current_date).days
        denominator = 366 if _is_leap_year(current_date.year) else 365

        total_fraction += (
            Decimal(actual_days) / Decimal(denominator)
        )

        current_date = segment_end

    return total_fraction


def thirty_360_us(
    start_date: date,
    end_date: date,
) -> Decimal:
    """Calculate the 30/360 US (NASD) year fraction."""

    _validate_dates(start_date, end_date)

    start_day = start_date.day
    end_day = end_date.day

    # US/NASD adjustment for the last day of February.
    start_is_last_february = (
        start_date.month == 2
        and start_day == (
            date(start_date.year, 3, 1) - date(start_date.year, 2, 1)
        ).days
    )

    end_is_last_february = (
        end_date.month == 2
        and end_day == (
            date(end_date.year, 3, 1) - date(end_date.year, 2, 1)
        ).days
    )

    if start_is_last_february:
        start_day = 30

    if end_is_last_february and start_is_last_february:
        end_day = 30

    if start_day == 31:
        start_day = 30

    if end_day == 31 and start_day >= 30:
        end_day = 30

    day_count = (
        360 * (end_date.year - start_date.year)
        + 30 * (end_date.month - start_date.month)
        + end_day
        - start_day
    )

    return Decimal(day_count) / Decimal(360)


def year_fraction(
    start_date: date,
    end_date: date,
    convention: DayCountConvention,
) -> Decimal:
    """Calculate a year fraction using the selected convention."""

    if not isinstance(convention, DayCountConvention):
        raise TypeError("convention must be a DayCountConvention")

    calculators = {
        DayCountConvention.ACTUAL_ACTUAL_ISDA: actual_actual_isda,
        DayCountConvention.ACTUAL_360: actual_360,
        DayCountConvention.ACTUAL_365_FIXED: actual_365_fixed,
        DayCountConvention.THIRTY_360_US: thirty_360_us,
    }

    return calculators[convention](start_date, end_date)
