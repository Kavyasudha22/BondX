
from datetime import date

import pytest

from bondx.conventions.schedule import (
    StubType,
    DateGenerationRule,
    generate_schedule,
)


def test_short_first_coupon_forward():
    result = generate_schedule(
        start_date=date(2026, 1, 15),
        maturity_date=date(2028, 1, 1),
        frequency=2,
        stub_type=StubType.SHORT_FIRST,
        first_coupon_date=date(2026, 7, 1),
    )

    assert result == (
        date(2026, 1, 15),
        date(2026, 7, 1),
        date(2027, 1, 1),
        date(2027, 7, 1),
        date(2028, 1, 1),
    )


def test_short_first_coupon_backward():
    result = generate_schedule(
        start_date=date(2026, 1, 15),
        maturity_date=date(2028, 1, 1),
        frequency=2,
        stub_type=StubType.SHORT_FIRST,
        rule=DateGenerationRule.BACKWARD,
    )

    assert result[0] == date(2026, 1, 15)
    assert result[-1] == date(2028, 1, 1)


def test_short_last_coupon_forward():
    result = generate_schedule(
        start_date=date(2026, 1, 1),
        maturity_date=date(2027, 10, 15),
        frequency=2,
        stub_type=StubType.SHORT_LAST,
    )

    assert result == (
        date(2026, 1, 1),
        date(2026, 7, 1),
        date(2027, 1, 1),
        date(2027, 7, 1),
        date(2027, 10, 15),
    )


def test_backward_short_last_requires_anchor():
    with pytest.raises(ValueError):
        generate_schedule(
            start_date=date(2026, 1, 1),
            maturity_date=date(2027, 10, 15),
            frequency=2,
            stub_type=StubType.SHORT_LAST,
            rule=DateGenerationRule.BACKWARD,
        )


def test_short_first_requires_first_coupon_anchor():
    with pytest.raises(ValueError):
        generate_schedule(
            start_date=date(2026, 1, 15),
            maturity_date=date(2028, 1, 1),
            frequency=2,
            stub_type=StubType.SHORT_FIRST,
        )
def test_long_first_coupon_forward():
    result = generate_schedule(
        start_date=date(2026, 1, 15),
        maturity_date=date(2028, 1, 1),
        frequency=2,
        stub_type=StubType.LONG_FIRST,
        first_coupon_date=date(2026, 7, 1),
    )

    assert result == (
        date(2026, 1, 15),
        date(2027, 1, 1),
        date(2027, 7, 1),
        date(2028, 1, 1),
    )


def test_long_first_requires_anchor():
    with pytest.raises(ValueError):
        generate_schedule(
            start_date=date(2026, 1, 15),
            maturity_date=date(2028, 1, 1),
            frequency=2,
            stub_type=StubType.LONG_FIRST,
        )


def test_long_last_coupon_forward():
    result = generate_schedule(
        start_date=date(2026, 1, 1),
        maturity_date=date(2027, 10, 15),
        frequency=2,
        stub_type=StubType.LONG_LAST,
        penultimate_coupon_date=date(2027, 7, 1),
    )

    assert result == (
        date(2026, 1, 1),
        date(2026, 7, 1),
        date(2027, 1, 1),
        date(2027, 10, 15),
    )

def test_long_last_requires_anchor():
    with pytest.raises(ValueError):
        generate_schedule(
            start_date=date(2026, 1, 1),
            maturity_date=date(2027, 10, 15),
            frequency=2,
            stub_type=StubType.LONG_LAST,
        )
def test_long_first_coupon_backward():
    result = generate_schedule(
        start_date=date(2026, 1, 15),
        maturity_date=date(2028, 1, 1),
        frequency=2,
        stub_type=StubType.LONG_FIRST,
        rule=DateGenerationRule.BACKWARD,
        first_coupon_date=date(2026, 7, 1),
    )

    assert result == (
        date(2026, 1, 15),
        date(2027, 1, 1),
        date(2027, 7, 1),
        date(2028, 1, 1),
    )


def test_long_last_coupon_backward():
    result = generate_schedule(
        start_date=date(2026, 1, 1),
        maturity_date=date(2027, 10, 15),
        frequency=2,
        stub_type=StubType.LONG_LAST,
        rule=DateGenerationRule.BACKWARD,
        penultimate_coupon_date=date(2027, 4, 15),
    )

    assert result == (
        date(2026, 1, 1),
        date(2026, 4, 15),
        date(2026, 10, 15),
        date(2027, 10, 15),
    )

def test_short_first_rejects_anchor_outside_short_period():
    with pytest.raises(ValueError):
        generate_schedule(
            start_date=date(2026, 1, 15),
            maturity_date=date(2028, 9, 1),
            frequency=2,
            stub_type=StubType.SHORT_FIRST,
            first_coupon_date=date(2026, 9, 1),
        )


def test_long_first_rejects_missing_regular_coupon_cycle():
    with pytest.raises(ValueError):
        generate_schedule(
            start_date=date(2026, 1, 15),
            maturity_date=date(2028, 1, 1),
            frequency=2,
            stub_type=StubType.LONG_FIRST,
            first_coupon_date=date(2026, 8, 1),
        )


def test_long_last_rejects_invalid_coupon_anchor():
    with pytest.raises(ValueError):
        generate_schedule(
            start_date=date(2026, 1, 1),
            maturity_date=date(2027, 10, 15),
            frequency=2,
            stub_type=StubType.LONG_LAST,
            penultimate_coupon_date=date(2027, 4, 1),
        )


def test_long_last_backward_rejects_invalid_coupon_anchor():
    with pytest.raises(ValueError):
        generate_schedule(
            start_date=date(2026, 1, 1),
            maturity_date=date(2027, 10, 15),
            frequency=2,
            stub_type=StubType.LONG_LAST,
            rule=DateGenerationRule.BACKWARD,
            penultimate_coupon_date=date(2027, 4, 1),
        )