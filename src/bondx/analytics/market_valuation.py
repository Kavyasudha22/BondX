
from dataclasses import dataclass
from decimal import Decimal

from bondx.analytics.cashflows import generate_coupon_cashflows
from bondx.analytics.pricing import calculate_bond_valuation
from bondx.analytics.ytm import calculate_ytm
from bondx.analytics.risk import (
    calculate_duration,
    calculate_convexity,
)
from bondx.conventions.day_count import DayCountConvention
from bondx.core.models import BondTerms
from bondx.market_data.models import MarketQuote


@dataclass(frozen=True)
class BondMarketAnalysis:
    instrument_id: str
    market_clean_price_per_100: Decimal
    model_clean_price_per_100: Decimal
    model_dirty_price_per_100: Decimal
    accrued_interest_per_100: Decimal
    implied_ytm: Decimal
    quoted_yield: Decimal
    macaulay_duration: Decimal
    modified_duration: Decimal
    convexity: Decimal
    price_difference_per_100: Decimal


def analyze_bond_market_quote(
    bond: BondTerms,
    quote: MarketQuote,
    convention: DayCountConvention,
) -> BondMarketAnalysis:

    if not isinstance(bond, BondTerms):
        raise TypeError("bond must be a BondTerms instance")

    if not isinstance(quote, MarketQuote):
        raise TypeError("quote must be a MarketQuote instance")

    if not isinstance(convention, DayCountConvention):
        raise TypeError("convention must be a DayCountConvention")

    settlement_date = quote.observation_date
    face_value = bond.face_value

    cashflows = generate_coupon_cashflows(
        bond=bond,
        convention=convention,
    )

    valuation = calculate_bond_valuation(
        cashflows=cashflows,
        settlement_date=settlement_date,
        annual_yield=quote.annual_yield,
        frequency=bond.coupon_frequency_per_year,
        convention=convention,
    )

    scale = Decimal("100") / face_value

    accrued_per_100 = valuation.accrued_interest * scale

    model_clean_per_100 = valuation.clean_price * scale
    model_dirty_per_100 = valuation.dirty_price * scale

    market_dirty_price = (
        quote.clean_price + accrued_per_100
    ) / scale

    implied_ytm = calculate_ytm(
        cashflows=cashflows,
        settlement_date=settlement_date,
        market_dirty_price=market_dirty_price,
        frequency=bond.coupon_frequency_per_year,
        convention=convention,
        tolerance=Decimal("0.000000000001"),
        max_iterations=300,
    )

    duration = calculate_duration(
        cashflows=cashflows,
        settlement_date=settlement_date,
        annual_yield=quote.annual_yield,
        frequency=bond.coupon_frequency_per_year,
        convention=convention,
    )

    convexity = calculate_convexity(
        cashflows=cashflows,
        settlement_date=settlement_date,
        annual_yield=quote.annual_yield,
        frequency=bond.coupon_frequency_per_year,
        convention=convention,
    )

    return BondMarketAnalysis(
        instrument_id=quote.instrument_id,
        market_clean_price_per_100=quote.clean_price,
        model_clean_price_per_100=model_clean_per_100,
        model_dirty_price_per_100=model_dirty_per_100,
        accrued_interest_per_100=accrued_per_100,
        implied_ytm=implied_ytm,
        quoted_yield=quote.annual_yield,
        macaulay_duration=duration.macaulay_duration,
        modified_duration=duration.modified_duration,
        convexity=convexity,
        price_difference_per_100=(
            model_clean_per_100 - quote.clean_price
        ),
    )
