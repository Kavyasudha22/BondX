
from datetime import date

import pytest

from bondx.conventions.date_utils import (
    add_months,
    months_per_coupon_period,
)


def test_add_one_month_to_january_31_non_leap_year():
    result = add_months(date(2027, 1, 31), 1)

    assert result == date(2027, 2, 28)


def test_add_one_month_to_january_31_leap_year():
    result = add_months(date(2028, 1, 31), 1)

    assert result == date(2028, 2, 29)


def test_add_two_months_to_january_31():
    result = add_months(date(2027, 1, 31), 2)

    assert result == date(2027, 3, 31)


def test_end_of_month_preservation():
    result = add_months(
        date(2027, 8, 31),
        6,
        end_of_month=True,
    )

    assert result == date(2028, 2, 29)


def test_end_of_month_disabled():
    result = add_months(
        date(2027, 8, 31),
        6,
        end_of_month=False,
    )

    assert result == date(2028, 2, 29)


def test_negative_month_offset():
    result = add_months(date(2028, 3, 31), -1)

    assert result == date(2028, 2, 29)


def test_annual_frequency():
    assert months_per_coupon_period(1) == 12


def test_semiannual_frequency():
    assert months_per_coupon_period(2) == 6


def test_quarterly_frequency():
    assert months_per_coupon_period(4) == 3


def test_monthly_frequency():
    assert months_per_coupon_period(12) == 1


def test_invalid_frequency():
    with pytest.raises(ValueError):
        months_per_coupon_period(5)
@pytest.mark.parametrize(
    "frequency, expected_months",
    [
        (1, 12),
        (2, 6),
        (3, 4),
        (4, 3),
        (6, 2),
        (12, 1),
    ],
)
def test_supported_coupon_frequencies(frequency, expected_months):
    assert months_per_coupon_period(frequency) == expected_months