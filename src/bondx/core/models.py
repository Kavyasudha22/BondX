
from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class BondTerms:
    """Represents the contractual terms of a fixed-rate bond."""

    face_value: Decimal
    annual_coupon_rate: Decimal
    issue_date: date
    maturity_date: date
    coupon_frequency_per_year: int

    def __post_init__(self) -> None:
        # Validate monetary and rate inputs.
        if not isinstance(self.face_value, Decimal):
            raise TypeError("face_value must be a Decimal")

        if not isinstance(self.annual_coupon_rate, Decimal):
            raise TypeError("annual_coupon_rate must be a Decimal")

        if not self.face_value.is_finite():
            raise ValueError("face_value must be finite")

        if not self.annual_coupon_rate.is_finite():
            raise ValueError("annual_coupon_rate must be finite")

        if self.face_value <= Decimal("0"):
            raise ValueError("face_value must be greater than zero")

        if self.annual_coupon_rate < Decimal("0"):
            raise ValueError("annual_coupon_rate cannot be negative")

        # Validate dates.
        if not isinstance(self.issue_date, date):
            raise TypeError("issue_date must be a date")

        if not isinstance(self.maturity_date, date):
            raise TypeError("maturity_date must be a date")

        if self.issue_date >= self.maturity_date:
            raise ValueError("issue_date must be before maturity_date")

        # Validate coupon frequency.
        if (
            not isinstance(self.coupon_frequency_per_year, int)
            or isinstance(self.coupon_frequency_per_year, bool)
        ):
            raise TypeError("coupon_frequency_per_year must be an integer")
        
        allowed_frequencies = {1, 2, 3, 4, 6, 12}

        if self.coupon_frequency_per_year not in allowed_frequencies:
            raise ValueError(
                "coupon_frequency_per_year must be one of 1, 2, 3, 4, 6, or 12"
            )
        
