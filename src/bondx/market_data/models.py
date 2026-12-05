
from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class MarketQuote:
    instrument_id: str
    observation_date: date
    clean_price: Decimal
    annual_yield: Decimal
    trading_volume: int

    def __post_init__(self) -> None:
        if not isinstance(self.instrument_id, str):
            raise TypeError("instrument_id must be a string")

        if not self.instrument_id.strip():
            raise ValueError("instrument_id cannot be empty")

        if not isinstance(self.observation_date, date):
            raise TypeError("observation_date must be a date")

        if not isinstance(self.clean_price, Decimal):
            raise TypeError("clean_price must be a Decimal")

        if not self.clean_price.is_finite():
            raise ValueError("clean_price must be finite")

        if self.clean_price <= Decimal("0"):
            raise ValueError("clean_price must be positive")

        if not isinstance(self.annual_yield, Decimal):
            raise TypeError("annual_yield must be a Decimal")

        if not self.annual_yield.is_finite():
            raise ValueError("annual_yield must be finite")

        if not isinstance(self.trading_volume, int) or isinstance(
            self.trading_volume, bool
        ):
            raise TypeError("trading_volume must be an integer")

        if self.trading_volume < 0:
            raise ValueError("trading_volume cannot be negative")
