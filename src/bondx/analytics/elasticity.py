
"""Price elasticity of demand calculations."""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class DemandObservation:
    """Observed market price and corresponding demand quantity."""

    market_price: Decimal
    quantity_demanded: Decimal

    def __post_init__(self):
        if not isinstance(self.market_price, Decimal):
            raise TypeError("market_price must be a Decimal")

        if not isinstance(self.quantity_demanded, Decimal):
            raise TypeError("quantity_demanded must be a Decimal")

        if not self.market_price.is_finite():
            raise ValueError("market_price must be finite")

        if not self.quantity_demanded.is_finite():
            raise ValueError("quantity_demanded must be finite")

        if self.market_price <= 0:
            raise ValueError("market_price must be positive")

        if self.quantity_demanded <= 0:
            raise ValueError("quantity_demanded must be positive")


def calculate_price_elasticity(
    observation_1: DemandObservation,
    observation_2: DemandObservation,
) -> Decimal:
    """Calculate midpoint price elasticity of demand.

    A negative result indicates that demand decreases as price rises.
    """

    if not isinstance(observation_1, DemandObservation):
        raise TypeError("observation_1 must be a DemandObservation")

    if not isinstance(observation_2, DemandObservation):
        raise TypeError("observation_2 must be a DemandObservation")

    price_change = (
        observation_2.market_price - observation_1.market_price
    )

    if price_change == 0:
        raise ValueError("Market prices must be different")

    quantity_change = (
        observation_2.quantity_demanded
        - observation_1.quantity_demanded
    )

    average_price = (
        observation_1.market_price + observation_2.market_price
    ) / Decimal("2")

    average_quantity = (
        observation_1.quantity_demanded
        + observation_2.quantity_demanded
    ) / Decimal("2")

    percentage_quantity_change = quantity_change / average_quantity
    percentage_price_change = price_change / average_price

    return (
        percentage_quantity_change / percentage_price_change
    )
