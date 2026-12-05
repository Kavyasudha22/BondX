
from datetime import date, datetime
from decimal import Decimal

import pytest

from bondx.core.models import BondTerms



def create_valid_bond():
    return BondTerms(
        face_value=Decimal("1000"),
        annual_coupon_rate=Decimal("0.05"),
        issue_date=date(2026, 1, 1),
        maturity_date=date(2031, 1, 1),
        coupon_frequency_per_year=2,
    )


def test_valid_bond_can_be_created():
    bond = create_valid_bond()

    assert bond.face_value == Decimal("1000")
    assert bond.annual_coupon_rate == Decimal("0.05")
    assert bond.coupon_frequency_per_year == 2


def test_face_value_must_be_positive():
    with pytest.raises(ValueError):
        BondTerms(
            face_value=Decimal("0"),
            annual_coupon_rate=Decimal("0.05"),
            issue_date=date(2026, 1, 1),
            maturity_date=date(2031, 1, 1),
            coupon_frequency_per_year=2,
        )


def test_coupon_rate_cannot_be_negative():
    with pytest.raises(ValueError):
        BondTerms(
            face_value=Decimal("1000"),
            annual_coupon_rate=Decimal("-0.01"),
            issue_date=date(2026, 1, 1),
            maturity_date=date(2031, 1, 1),
            coupon_frequency_per_year=2,
        )


def test_issue_date_must_be_before_maturity_date():
    with pytest.raises(ValueError):
        BondTerms(
            face_value=Decimal("1000"),
            annual_coupon_rate=Decimal("0.05"),
            issue_date=date(2031, 1, 1),
            maturity_date=date(2026, 1, 1),
            coupon_frequency_per_year=2,
        )


def test_coupon_frequency_must_be_supported():
    with pytest.raises(ValueError):
        BondTerms(
            face_value=Decimal("1000"),
            annual_coupon_rate=Decimal("0.05"),
            issue_date=date(2026, 1, 1),
            maturity_date=date(2030, 1, 1),
            coupon_frequency_per_year=5,
        )


def test_bond_terms_are_immutable():
    bond = create_valid_bond()

    with pytest.raises(AttributeError):
        bond.face_value = Decimal("2000")

def test_bond_dates_must_not_be_datetime():
    with pytest.raises(TypeError):
        BondTerms(
            face_value=Decimal("1000"),
            annual_coupon_rate=Decimal("0.05"),
            issue_date=datetime(2026, 1, 1, 12, 0),
            maturity_date=datetime(2031, 1, 1, 12, 0),
            coupon_frequency_per_year=2,
        )