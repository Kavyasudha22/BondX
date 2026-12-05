
from datetime import date
from decimal import Decimal

import pytest

from bondx.analytics.market_valuation import analyze_bond_market_quote
from bondx.conventions.day_count import DayCountConvention
from bondx.core.models import BondTerms
from bondx.market_data.models import MarketQuote
from bondx.analytics.cashflows import generate_coupon_cashflows
from bondx.analytics.pricing import calculate_dirty_price


@pytest.fixture
def sample_bond():
    return BondTerms(
        face_value=Decimal("1000"),
        annual_coupon_rate=Decimal("0.06"),
        issue_date=date(2025, 1, 1),
        maturity_date=date(2030, 1, 1),
        coupon_frequency_per_year=2,
    )


@pytest.fixture
def sample_quote():
    return MarketQuote(
        instrument_id="BOND-001",
        observation_date=date(2026, 4, 1),
        clean_price=Decimal("98.75"),
        annual_yield=Decimal("0.0525"),
        trading_volume=1000,
    )


def test_market_valuation_returns_all_metrics(sample_bond, sample_quote):
    result = analyze_bond_market_quote(
        bond=sample_bond,
        quote=sample_quote,
        convention=DayCountConvention.ACTUAL_365_FIXED,
    )

    assert result.instrument_id == "BOND-001"
    assert result.market_clean_price_per_100 == Decimal("98.75")

    assert result.model_clean_price_per_100.is_finite()
    assert result.model_dirty_price_per_100.is_finite()
    assert result.accrued_interest_per_100.is_finite()

    assert result.implied_ytm.is_finite()
    assert result.macaulay_duration > 0
    assert result.modified_duration > 0
    assert result.convexity > 0


def test_market_valuation_uses_per_100_price_scale(
    sample_bond,
    sample_quote,
):
    result = analyze_bond_market_quote(
        sample_bond,
        sample_quote,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    assert result.market_clean_price_per_100 == Decimal("98.75")

    # A ₹1,000 face-value bond must be normalized
    # to a quotation per ₹100 face value.
    assert result.model_clean_price_per_100 < Decimal("200")
    assert result.model_dirty_price_per_100 < Decimal("200")


def test_implied_ytm_is_consistent_with_market_dirty_price(
    sample_bond,
    sample_quote,
):
    result = analyze_bond_market_quote(
        sample_bond,
        sample_quote,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    assert result.implied_ytm > Decimal("-2")
    assert result.implied_ytm < Decimal("10")


def test_rejects_invalid_bond_type(sample_quote):
    with pytest.raises(TypeError):
        analyze_bond_market_quote(
            bond="invalid",
            quote=sample_quote,
            convention=DayCountConvention.ACTUAL_365_FIXED,
        )


def test_rejects_invalid_quote_type(sample_bond):
    with pytest.raises(TypeError):
        analyze_bond_market_quote(
            bond=sample_bond,
            quote="invalid",
            convention=DayCountConvention.ACTUAL_365_FIXED,
        )


def test_implied_ytm_reproduces_market_dirty_price(
    sample_bond,
    sample_quote,
):
    convention = DayCountConvention.ACTUAL_365_FIXED

    result = analyze_bond_market_quote(
        bond=sample_bond,
        quote=sample_quote,
        convention=convention,
    )

    cashflows = generate_coupon_cashflows(
        bond=sample_bond,
        convention=convention,
    )

    reconstructed_dirty_price = calculate_dirty_price(
        cashflows=cashflows,
        settlement_date=sample_quote.observation_date,
        annual_yield=result.implied_ytm,
        frequency=sample_bond.coupon_frequency_per_year,
        convention=convention,
    )

    market_dirty_price = (
        sample_quote.clean_price
        + result.accrued_interest_per_100
    ) * sample_bond.face_value / Decimal("100")

    assert abs(
        reconstructed_dirty_price - market_dirty_price
    ) <= Decimal("0.000001")


def test_price_difference_matches_model_minus_market(
    sample_bond,
    sample_quote,
):
    result = analyze_bond_market_quote(
        bond=sample_bond,
        quote=sample_quote,
        convention=DayCountConvention.ACTUAL_365_FIXED,
    )

    expected_difference = (
        result.model_clean_price_per_100
        - result.market_clean_price_per_100
    )

    assert result.price_difference_per_100 == expected_difference

def test_market_analysis_result_is_immutable(
    sample_bond,
    sample_quote,
):
    result = analyze_bond_market_quote(
        bond=sample_bond,
        quote=sample_quote,
        convention=DayCountConvention.ACTUAL_365_FIXED,
    )

    with pytest.raises(AttributeError):
        result.implied_ytm = Decimal("0.05")
