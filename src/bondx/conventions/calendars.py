
"""Business-day calendars and date adjustment conventions."""

from dataclasses import dataclass, field
from datetime import date


@dataclass(frozen=True)
class HolidayCalendar:
    """Represents a calendar with weekends and configured holidays."""

    holidays: frozenset[date] = field(default_factory=frozenset)
    weekend_days: frozenset[int] = field(
        default_factory=lambda: frozenset({5, 6})
    )

    def __post_init__(self) -> None:
        if not all(isinstance(day, date) for day in self.holidays):
            raise TypeError("All holidays must be date objects")

        if not all(
            isinstance(day, int)
            and not isinstance(day, bool)
            and 0 <= day <= 6
            for day in self.weekend_days
        ):
            raise ValueError(
                "Weekend days must be integers from 0 (Monday) to 6 (Sunday)"
            )

        if len(self.weekend_days) == 7:
            raise ValueError("At least one weekday must be a business day")

    def is_business_day(self, value: date) -> bool:
        """Return True when the date is neither a weekend nor a holiday."""

        if not isinstance(value, date):
            raise TypeError("value must be a date")

        return (
            value.weekday() not in self.weekend_days
            and value not in self.holidays
        )


def adjust_business_day(
    value: date,
    convention: str,
    calendar: HolidayCalendar,
) -> date:
    """Adjust a date using a supported business-day convention.

    Supported conventions:
        unadjusted
        following
        modified_following
        preceding
    """

    if not isinstance(value, date):
        raise TypeError("value must be a date")

    if not isinstance(calendar, HolidayCalendar):
        raise TypeError("calendar must be a HolidayCalendar")

    supported_conventions = {
        "unadjusted",
        "following",
        "modified_following",
        "preceding",
    }

    if convention not in supported_conventions:
        raise ValueError("Unsupported business-day convention")

    if convention == "unadjusted":
        return value

    if calendar.is_business_day(value):
        return value

    if convention in {"following", "modified_following"}:
        adjusted = value

        while not calendar.is_business_day(adjusted):
            adjusted = date.fromordinal(adjusted.toordinal() + 1)

        if (
            convention == "modified_following"
            and adjusted.month != value.month
        ):
            return adjust_business_day(
                value,
                "preceding",
                calendar,
            )

        return adjusted

    adjusted = value

    while not calendar.is_business_day(adjusted):
        adjusted = date.fromordinal(adjusted.toordinal() - 1)

    return adjusted

def adjust_payment_dates(
    payment_dates: tuple[date, ...],
    convention: str,
    calendar: HolidayCalendar,
) -> tuple[date, ...]:
    """Adjust contractual payment dates without changing accrual dates."""

    if not isinstance(payment_dates, tuple):
        raise TypeError("payment_dates must be a tuple")

    if not payment_dates:
        raise ValueError("payment_dates cannot be empty")

    if any(not isinstance(day, date) for day in payment_dates):
        raise TypeError("All payment dates must be date objects")

    if any(
        current <= previous
        for previous, current in zip(payment_dates, payment_dates[1:])
    ):
        raise ValueError("Payment dates must be strictly increasing")

    adjusted_dates = tuple(
        adjust_business_day(day, convention, calendar)
        for day in payment_dates
    )

    if any(
        current <= previous
        for previous, current in zip(
            adjusted_dates,
            adjusted_dates[1:],
        )
    ):
        raise ValueError(
            "Business-day adjustment produced duplicate or "
            "non-increasing payment dates"
        )

    return adjusted_dates
