from decimal import Decimal
from datetime import date, datetime

import pytest

from bondx.conventions.day_count import (
    DayCountConvention,
    actual_360,
    actual_365_fixed,
    actual_actual_isda,
    thirty_360_us,
    year_fraction,
)


def test_actual_360():
    result = actual_360(
        date(2027, 1, 1),
        date(2027, 4, 1),
    )

    assert result == Decimal(90) / Decimal(360)


def test_actual_365_fixed():
    result = actual_365_fixed(
        date(2027, 1, 1),
        date(2027, 4, 1),
    )

    assert result == Decimal(90) / Decimal(365)


def test_actual_actual_isda_normal_year():
    result = actual_actual_isda(
        date(2027, 1, 1),
        date(2028, 1, 1),
    )

    assert result == Decimal("1")


def test_actual_actual_isda_leap_year():
    result = actual_actual_isda(
        date(2024, 1, 1),
        date(2025, 1, 1),
    )

    assert result == Decimal("1")


def test_actual_actual_crosses_leap_year():
    result = actual_actual_isda(
        date(2023, 7, 1),
        date(2024, 7, 1),
    )

    expected = (
        Decimal(184) / Decimal(365)
        + Decimal(182) / Decimal(366)
    )

    assert result == expected


def test_thirty_360_us():
    result = thirty_360_us(
        date(2027, 1, 1),
        date(2027, 4, 1),
    )

    assert result == Decimal("0.25")


def test_year_fraction_dispatch():
    result = year_fraction(
        date(2027, 1, 1),
        date(2027, 4, 1),
        DayCountConvention.ACTUAL_360,
    )

    assert result == Decimal(90) / Decimal(360)


def test_invalid_convention():
    with pytest.raises(TypeError):
        year_fraction(
            date(2027, 1, 1),
            date(2027, 4, 1),
            "actual_360",
        )


def test_start_date_must_be_before_end_date():
    with pytest.raises(ValueError):
        actual_360(
            date(2027, 4, 1),
            date(2027, 1, 1),
        )


def test_same_dates_are_rejected():
    with pytest.raises(ValueError):
        actual_365_fixed(
            date(2027, 1, 1),
            date(2027, 1, 1),
        )
def test_thirty_360_us_february_to_march():
    start = date(2027, 2, 28)
    end = date(2027, 3, 31)

    result = thirty_360_us(start, end)

    assert result == Decimal(30) / Decimal(360)


def test_thirty_360_us_january_31_to_february_28():
    start = date(2027, 1, 31)
    end = date(2027, 2, 28)

    result = thirty_360_us(start, end)

    assert result == Decimal(28) / Decimal(360)


def test_thirty_360_us_march_31_to_april_30():
    start = date(2027, 3, 31)
    end = date(2027, 4, 30)

    result = thirty_360_us(start, end)

    assert result == Decimal(30) / Decimal(360)


def test_thirty_360_us_across_year_end():
    start = date(2026, 12, 31)
    end = date(2027, 1, 31)

    result = thirty_360_us(start, end)

    assert result == Decimal(30) / Decimal(360)


def test_day_count_rejects_datetime_inputs():
    with pytest.raises(TypeError):
        actual_360(
            datetime(2027, 1, 1, 12, 0),
            datetime(2027, 4, 1, 12, 0),
        )