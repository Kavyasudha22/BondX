import calendar
from datetime import date


def add_months(
    original_date: date,
    months: int,
    end_of_month: bool = False,
) -> date:
    """
    Add calendar months to a date.

    If end_of_month is True and the original date is the last
    calendar day of its month, the result is also month-end.

    Otherwise, the original day is preserved where possible,
    and clamped to the last valid day of the target month.
    """

    if not isinstance(original_date, date):
        raise TypeError("original_date must be a date")

    if not isinstance(months, int):
        raise TypeError("months must be an integer")

    if isinstance(months, bool):
        raise TypeError("months must be an integer, not a boolean")

    if not isinstance(end_of_month, bool):
        raise TypeError("end_of_month must be a boolean")

    # Convert year and month into an absolute month index.
    month_index = (
        original_date.year * 12
        + original_date.month - 1
        + months
    )

    target_year, zero_based_month = divmod(month_index, 12)
    target_month = zero_based_month + 1

    # Checking whether the original date is month-end or not.
    original_last_day = calendar.monthrange(
        original_date.year,
        original_date.month,
    )[1]

    target_last_day = calendar.monthrange(
        target_year,
        target_month,
    )[1]

    if end_of_month and original_date.day == original_last_day:
        target_day = target_last_day
    else:
        target_day = min(original_date.day, target_last_day)

    return date(target_year, target_month, target_day)


def months_per_coupon_period(frequency: int) -> int:
    """Return the number of calendar months between coupon dates."""

    frequency_to_months = {
        1: 12,
        2: 6,
        3: 4,
        4: 3,
        6: 2,
        12: 1,
    }

    try:
        return frequency_to_months[frequency]
    except KeyError:
        raise ValueError(
            "Frequency must be 1, 2, 4, or 12"
        ) from None
