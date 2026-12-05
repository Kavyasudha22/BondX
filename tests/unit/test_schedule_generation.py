
from datetime import date

import pytest

from bondx.conventions.schedule import (
    DateGenerationRule,
    generate_regular_schedule,
)


def test_semiannual_forward_schedule():
    result = generate_regular_schedule(
        date(2026, 1, 1),
        date(2028, 1, 1),
        2,
    )

    assert result == (
        date(2026, 1, 1),
        date(2026, 7, 1),
        date(2027, 1, 1),
        date(2027, 7, 1),
        date(2028, 1, 1),
    )


def test_semiannual_backward_schedule():
    result = generate_regular_schedule(
        date(2026, 1, 1),
        date(2028, 1, 1),
        2,
        rule=DateGenerationRule.BACKWARD,
    )

    assert result == (
        date(2026, 1, 1),
        date(2026, 7, 1),
        date(2027, 1, 1),
        date(2027, 7, 1),
        date(2028, 1, 1),
    )


def test_quarterly_schedule():
    result = generate_regular_schedule(
        date(2026, 1, 1),
        date(2027, 1, 1),
        4,
    )

    assert len(result) == 5


def test_leap_year_schedule():
    result = generate_regular_schedule(
        date(2027, 8, 31),
        date(2028, 8, 31),
        2,
        end_of_month=True,
    )

    assert result == (
        date(2027, 8, 31),
        date(2028, 2, 29),
        date(2028, 8, 31),
    )


def test_schedule_dates_are_strictly_increasing():
    result = generate_regular_schedule(
        date(2026, 1, 1),
        date(2028, 1, 1),
        2,
    )

    assert all(
        first < second
        for first, second in zip(result, result[1:])
    )


def test_invalid_date_range():
    with pytest.raises(ValueError):
        generate_regular_schedule(
            date(2028, 1, 1),
            date(2026, 1, 1),
            2,
        )


def test_irregular_period_is_rejected_for_now():
    with pytest.raises(ValueError):
        generate_regular_schedule(
            date(2026, 1, 1),
            date(2027, 3, 1),
            2,
        )




@pytest.mark.parametrize(
    "start_date,maturity_date,frequency",
    [
        (date(2026, 1, 15), date(2030, 1, 15), 2),
        (date(2026, 2, 28), date(2029, 2, 28), 4),
        (date(2026, 3, 31), date(2031, 3, 31), 1),
        (date(2024, 2, 29), date(2028, 2, 29), 1),
        (date(2026, 1, 31), date(2028, 1, 31), 12),
        (date(2025, 6, 30), date(2030, 6, 30), 2),
    ],
)
def test_regular_schedule_supports_multiple_date_ranges(
    start_date,
    maturity_date,
    frequency,
):
    result = generate_regular_schedule(
        start_date=start_date,
        maturity_date=maturity_date,
        frequency=frequency,
        rule=DateGenerationRule.FORWARD,
    )

    assert result[0] == start_date
    assert result[-1] == maturity_date

    assert all(
        result[index] < result[index + 1]
        for index in range(len(result) - 1)
    )

@pytest.mark.parametrize(
    "start_date,maturity_date,frequency",
    [
        (date(2026, 1, 15), date(2028, 1, 15), 2),
        (date(2026, 1, 15), date(2028, 1, 15), 4),
        (date(2026, 1, 15), date(2029, 1, 15), 1),
        (date(2026, 1, 31), date(2027, 1, 31), 12),
        (date(2026, 6, 30), date(2028, 6, 30), 2),
    ],
)
@pytest.mark.parametrize(
    "rule",
    [
        DateGenerationRule.FORWARD,
        DateGenerationRule.BACKWARD,
    ],
)
def test_schedule_invariants_for_multiple_dates(
    start_date,
    maturity_date,
    frequency,
    rule,
):
    schedule = generate_regular_schedule(
        start_date=start_date,
        maturity_date=maturity_date,
        frequency=frequency,
        rule=rule,
    )

    # Invariant 1: Schedule must begin on the requested start date.
    assert schedule[0] == start_date

    # Invariant 2: Schedule must end on the requested maturity date.
    assert schedule[-1] == maturity_date

    # Invariant 3: Every coupon date must be strictly increasing.
    for index in range(len(schedule) - 1):
        assert schedule[index] < schedule[index + 1]

    # Invariant 4: Every generated date must be a date object.
    assert all(isinstance(coupon_date, date) for coupon_date in schedule)

@pytest.mark.parametrize(
    "start_date,maturity_date,frequency,expected",
    [
        (
            date(2026, 1, 31),
            date(2026, 7, 31),
            2,
            (
                date(2026, 1, 31),
                date(2026, 7, 31),
            ),
        ),
        (
            date(2024, 2, 29),
            date(2025, 2, 28),
            1,
            (
                date(2024, 2, 29),
                date(2025, 2, 28),
            ),
        ),
        (
            date(2026, 3, 31),
            date(2027, 3, 31),
            4,
            (
                date(2026, 3, 31),
                date(2026, 6, 30),
                date(2026, 9, 30),
                date(2026, 12, 31),
                date(2027, 3, 31),
            ),
        ),
    ],
)
def test_end_of_month_schedule_generation(
    start_date,
    maturity_date,
    frequency,
    expected,
):
    result = generate_regular_schedule(
        start_date=start_date,
        maturity_date=maturity_date,
        frequency=frequency,
        rule=DateGenerationRule.FORWARD,
        end_of_month=True,
    )

    assert result == expected
def test_schedule_starting_on_leap_day():
    result = generate_regular_schedule(
        start_date=date(2024, 2, 29),
        maturity_date=date(2028, 2, 29),
        frequency=1,
    )

    assert result == (
        date(2024, 2, 29),
        date(2025, 2, 28),
        date(2026, 2, 28),
        date(2027, 2, 28),
        date(2028, 2, 29),
    )