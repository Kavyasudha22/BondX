
from decimal import Decimal

import pytest

from bondx.analytics.elasticity import (
    DemandObservation,
    calculate_price_elasticity,
)


@pytest.fixture
def observation_1():
    return DemandObservation(
        market_price=Decimal("100"),
        quantity_demanded=Decimal("1000"),
    )


@pytest.fixture
def observation_2():
    return DemandObservation(
        market_price=Decimal("110"),
        quantity_demanded=Decimal("800"),
    )


def test_calculates_negative_price_elasticity(
    observation_1, observation_2
):
    result = calculate_price_elasticity(
        observation_1, observation_2
    )

    assert result < Decimal("0")


def test_calculates_expected_midpoint_elasticity(
    observation_1, observation_2
):
    result = calculate_price_elasticity(
        observation_1, observation_2
    )

    expected = Decimal("-7") / Decimal("3")

    assert abs(result - expected) < Decimal("0.0000000001")


def test_elasticity_is_unchanged_when_observations_are_reversed(
    observation_1, observation_2
):
    forward = calculate_price_elasticity(
        observation_1, observation_2
    )

    reverse = calculate_price_elasticity(
        observation_2, observation_1
    )

    assert abs(forward - reverse) < Decimal("0.0000000001")


def test_same_price_is_rejected(observation_1):
    observation_2 = DemandObservation(
        market_price=Decimal("100"),
        quantity_demanded=Decimal("900"),
    )

    with pytest.raises(ValueError):
        calculate_price_elasticity(
            observation_1, observation_2
        )


@pytest.mark.parametrize(
    "price, quantity",
    [
        (Decimal("0"), Decimal("100")),
        (Decimal("-10"), Decimal("100")),
        (Decimal("100"), Decimal("0")),
        (Decimal("100"), Decimal("-5")),
    ],
)
def test_observation_rejects_non_positive_values(price, quantity):
    with pytest.raises(ValueError):
        DemandObservation(
            market_price=price,
            quantity_demanded=quantity,
        )


def test_observation_rejects_float_price():
    with pytest.raises(TypeError):
        DemandObservation(
            market_price=100.0,
            quantity_demanded=Decimal("1000"),
        )


def test_observation_rejects_float_quantity():
    with pytest.raises(TypeError):
        DemandObservation(
            market_price=Decimal("100"),
            quantity_demanded=1000.0,
        )


def test_observation_rejects_non_finite_values():
    with pytest.raises(ValueError):
        DemandObservation(
            market_price=Decimal("NaN"),
            quantity_demanded=Decimal("1000"),
        )

def test_observation_rejects_infinite_values():
    with pytest.raises(ValueError):
        DemandObservation(
            market_price=Decimal("Infinity"),
            quantity_demanded=Decimal("1000"),
        )

    with pytest.raises(ValueError):
        DemandObservation(
            market_price=Decimal("100"),
            quantity_demanded=Decimal("Infinity"),
        )


def test_elasticity_rejects_invalid_observation_types():
    valid_observation = DemandObservation(
        market_price=Decimal("100"),
        quantity_demanded=Decimal("1000"),
    )

    with pytest.raises(TypeError):
        calculate_price_elasticity(
            "invalid",
            valid_observation,
        )

    with pytest.raises(TypeError):
        calculate_price_elasticity(
            valid_observation,
            None,
        )


def test_elasticity_is_zero_when_quantity_is_unchanged():
    first = DemandObservation(
        market_price=Decimal("100"),
        quantity_demanded=Decimal("1000"),
    )
    second = DemandObservation(
        market_price=Decimal("120"),
        quantity_demanded=Decimal("1000"),
    )

    result = calculate_price_elasticity(first, second)

    assert result == Decimal("0")