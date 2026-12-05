
from datetime import date

import pytest

from bondx.conventions.schedule import (
    StubType,
    DateGenerationRule,
    generate_schedule,
)


def test_short_first_is_less_than_one_coupon_period():
    result = generate_schedule(
        start_date=date(2026, 1, 15),
        maturity_date=date(2028, 1, 1),
        frequency=2,
        stub_type=StubType.SHORT_FIRST,
        first_coupon_date=date(2026, 7, 1),
    )

    first_period_days = (result[1] - result[0]).days
    regular_period_days = (
        date(2026, 7, 15) - date(2026, 1, 15)
    ).days

    assert first_period_days < regular_period_days


def test_long_first_is_more_than_one_coupon_period():
    result = generate_schedule(
        start_date=date(2026, 1, 15),
        maturity_date=date(2028, 1, 1),
        frequency=2,
        stub_type=StubType.LONG_FIRST,
        first_coupon_date=date(2026, 7, 1),
    )

    first_period_days = (result[1] - result[0]).days
    regular_period_days = (
        date(2026, 7, 15) - date(2026, 1, 15)
    ).days

    assert first_period_days > regular_period_days


def test_short_last_is_less_than_one_coupon_period():
    result = generate_schedule(
        start_date=date(2026, 1, 1),
        maturity_date=date(2027, 10, 15),
        frequency=2,
        stub_type=StubType.SHORT_LAST,
    )

    final_period_days = (result[-1] - result[-2]).days
    regular_period_days = (
        date(2028, 1, 1) - date(2027, 7, 1)
    ).days

    assert final_period_days < regular_period_days


def test_long_last_is_more_than_one_coupon_period():
    result = generate_schedule(
        start_date=date(2026, 1, 1),
        maturity_date=date(2027, 10, 15),
        frequency=2,
        stub_type=StubType.LONG_LAST,
        penultimate_coupon_date=date(2027, 7, 1),
    )

    final_period_days = (result[-1] - result[-2]).days
    regular_period_days = (
        date(2027, 7, 1) - date(2027, 1, 1)
    ).days

    assert final_period_days > regular_period_days


def test_backward_short_last_creates_a_short_final_period():
    result = generate_schedule(
        start_date=date(2026, 1, 15),
        maturity_date=date(2027, 10, 15),
        frequency=2,
        stub_type=StubType.SHORT_LAST,
        rule=DateGenerationRule.BACKWARD,
        penultimate_coupon_date=date(2027, 7, 15),
    )

    assert result == (
        date(2026, 1, 15),
        date(2026, 7, 15),
        date(2027, 1, 15),
        date(2027, 7, 15),
        date(2027, 10, 15),
    )

    assert (result[-1] - result[-2]).days < (
        date(2028, 1, 15) - date(2027, 7, 15)
    ).days


def test_backward_long_last_has_no_unintended_short_first_period():
    result = generate_schedule(
        start_date=date(2025, 10, 15),
        maturity_date=date(2027, 10, 15),
        frequency=2,
        stub_type=StubType.LONG_LAST,
        rule=DateGenerationRule.BACKWARD,
        penultimate_coupon_date=date(2027, 4, 15),
    )

    assert result == (
        date(2025, 10, 15),
        date(2026, 4, 15),
        date(2026, 10, 15),
        date(2027, 10, 15),
    )
def test_four_month_coupon_schedule():
    result = generate_schedule(
        start_date=date(2026, 1, 15),
        maturity_date=date(2027, 1, 15),
        frequency=3,
    )

    assert result == (
        date(2026, 1, 15),
        date(2026, 5, 15),
        date(2026, 9, 15),
        date(2027, 1, 15),
    )