
from datetime import date

import pytest

from bondx.conventions.calendars import (
    HolidayCalendar,
    adjust_business_day,
    adjust_payment_dates,
)


@pytest.fixture
def calendar():
    return HolidayCalendar(
        holidays=frozenset({
            date(2027, 1, 26),
            date(2027, 12, 25),
        })
    )


def test_weekday_is_business_day(calendar):
    assert calendar.is_business_day(date(2027, 1, 25))


def test_saturday_is_not_business_day(calendar):
    assert not calendar.is_business_day(date(2027, 1, 30))


def test_sunday_is_not_business_day(calendar):
    assert not calendar.is_business_day(date(2027, 1, 31))


def test_configured_holiday_is_not_business_day(calendar):
    assert not calendar.is_business_day(date(2027, 1, 26))


def test_following_adjustment(calendar):
    result = adjust_business_day(
        date(2027, 1, 30),
        "following",
        calendar,
    )

    assert result == date(2027, 2, 1)


def test_preceding_adjustment(calendar):
    result = adjust_business_day(
        date(2027, 1, 30),
        "preceding",
        calendar,
    )

    assert result == date(2027, 1, 29)


def test_modified_following_adjustment(calendar):
    result = adjust_business_day(
        date(2027, 1, 31),
        "modified_following",
        calendar,
    )

    assert result == date(2027, 1, 29)


def test_following_adjustment_skips_holiday(calendar):
    result = adjust_business_day(
        date(2027, 1, 26),
        "following",
        calendar,
    )

    assert result == date(2027, 1, 27)


def test_preceding_adjustment_skips_holiday(calendar):
    result = adjust_business_day(
        date(2027, 1, 26),
        "preceding",
        calendar,
    )

    assert result == date(2027, 1, 25)


def test_unadjusted_keeps_original_date(calendar):
    original = date(2027, 1, 30)

    result = adjust_business_day(
        original,
        "unadjusted",
        calendar,
    )

    assert result == original


def test_business_day_remains_unchanged(calendar):
    original = date(2027, 1, 25)

    result = adjust_business_day(
        original,
        "following",
        calendar,
    )

    assert result == original


def test_invalid_convention_is_rejected(calendar):
    with pytest.raises(ValueError):
        adjust_business_day(
            date(2027, 1, 30),
            "invalid",
            calendar,
        )


def test_invalid_date_is_rejected(calendar):
    with pytest.raises(TypeError):
        calendar.is_business_day("2027-01-25")


def test_calendar_rejects_invalid_weekend_day():
    with pytest.raises(ValueError):
        HolidayCalendar(weekend_days=frozenset({5, 7}))

def test_following_skips_consecutive_holidays():
    calendar = HolidayCalendar(
        holidays=frozenset({
            date(2027, 1, 26),
            date(2027, 1, 27),
        })
    )

    result = adjust_business_day(
        date(2027, 1, 26),
        "following",
        calendar,
    )

    assert result == date(2027, 1, 28)


def test_preceding_skips_consecutive_holidays():
    calendar = HolidayCalendar(
        holidays=frozenset({
            date(2027, 1, 26),
            date(2027, 1, 27),
        })
    )

    result = adjust_business_day(
        date(2027, 1, 27),
        "preceding",
        calendar,
    )

    assert result == date(2027, 1, 25)


def test_custom_weekend_days():
    # Friday and Saturday are weekends in this calendar.
    calendar = HolidayCalendar(
        weekend_days=frozenset({4, 5})
    )

    assert not calendar.is_business_day(date(2027, 1, 29))
    assert not calendar.is_business_day(date(2027, 1, 30))
    assert calendar.is_business_day(date(2027, 1, 31))


def test_adjust_payment_dates_preserves_original_dates():
    calendar = HolidayCalendar()

    contractual_dates = (
        date(2027, 1, 15),
        date(2027, 1, 16),  # Saturday
        date(2027, 1, 20),
    )

    adjusted_dates = adjust_payment_dates(
        contractual_dates,
        "following",
        calendar,
    )

    assert contractual_dates == (
        date(2027, 1, 15),
        date(2027, 1, 16),
        date(2027, 1, 20),
    )

    assert adjusted_dates == (
        date(2027, 1, 15),
        date(2027, 1, 18),
        date(2027, 1, 20),
    )


def test_adjust_payment_dates_rejects_collisions():
    calendar = HolidayCalendar()

    with pytest.raises(ValueError):
        adjust_payment_dates(
            (
                date(2027, 1, 16),
                date(2027, 1, 18),
            ),
            "following",
            calendar,
        )


def test_adjust_payment_dates_rejects_empty_dates():
    with pytest.raises(ValueError):
        adjust_payment_dates(
            (),
            "following",
            HolidayCalendar(),
        )
