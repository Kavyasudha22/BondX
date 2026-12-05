
from datetime import date
from decimal import Decimal

import QuantLib as ql
import pytest
from bondx.analytics.accrued_interest import calculate_accrued_interest
from bondx.analytics.risk import (
    calculate_duration,
    calculate_convexity,
)
from bondx.conventions.schedule import (
    StubType,
    DateGenerationRule,
)
from bondx.core.models import BondTerms
from bondx.conventions.day_count import DayCountConvention
from bondx.analytics.cashflows import generate_coupon_cashflows
from bondx.analytics.pricing import calculate_dirty_price

@pytest.mark.parametrize(
    "settlement_date",
    [
        date(2025, 1, 1),
        date(2026, 6, 15),
    ],
)
def test_bondx_price_matches_quantlib_reference(settlement_date):
    # 1. Define common bond inputs
    face_value = Decimal("1000")
    coupon_rate = Decimal("0.05")
    annual_yield = Decimal("0.04")

    issue_date = date(2025, 1, 1)
    maturity_date = date(2028, 1, 1)
    

    frequency = 1
    convention = DayCountConvention.ACTUAL_365_FIXED

    # 2. Calculate price using BondX
    bond = BondTerms(
        face_value=face_value,
        annual_coupon_rate=coupon_rate,
        issue_date=issue_date,
        maturity_date=maturity_date,
        coupon_frequency_per_year=frequency,
    )

    cashflows = generate_coupon_cashflows(
        bond=bond,
        convention=convention,
    )

    bondx_price = calculate_dirty_price(
        cashflows=cashflows,
        settlement_date=settlement_date,
        annual_yield=annual_yield,
        frequency=frequency,
        convention=convention,
    )

    # 3. Create equivalent QuantLib dates
    ql_issue_date = ql.Date(1, 1, 2025)
    ql_maturity_date = ql.Date(1, 1, 2028)
    ql_settlement_date = ql.Date(
        settlement_date.day,
        settlement_date.month,
        settlement_date.year,
    )
    # 4. Configure QuantLib conventions
    calendar = ql.NullCalendar()
    day_counter = ql.Actual365Fixed()

    schedule = ql.Schedule(
        ql_issue_date,
        ql_maturity_date,
        ql.Period(ql.Annual),
        calendar,
        ql.Unadjusted,
        ql.Unadjusted,
        ql.DateGeneration.Forward,
        False,
    )

    # 5. Construct the reference fixed-rate bond
    reference_bond = ql.FixedRateBond(
        0,
        float(face_value),
        schedule,
        [float(coupon_rate)],
        day_counter,
        ql.Unadjusted,
        100.0,
        ql_issue_date,
    )

    # 6. Calculate QuantLib dirty price
    quantlib_price_per_100 = reference_bond.dirtyPrice(
        float(annual_yield),
        day_counter,
        ql.Compounded,
        ql.Annual,
        ql_settlement_date,
    )

# Convert QuantLib's quoted price per 100
# into the actual currency amount for face value 1,000.
    quantlib_price = (
        quantlib_price_per_100 * float(face_value) / 100.0
    )

    # 7. Compare both results
    difference = abs(
        float(bondx_price) - quantlib_price
    )

    print("BondX price:", bondx_price)
    print("QuantLib price:", quantlib_price)
    print("Absolute difference:", difference)

    assert difference < 0.000001


@pytest.mark.parametrize(
    "settlement_date",
    [
        date(2026, 1, 1),
        date(2026, 4, 15),
    ],
)
def test_semiannual_bond_price_matches_quantlib(settlement_date):
    face_value = Decimal("1000")
    coupon_rate = Decimal("0.05")
    annual_yield = Decimal("0.04")

    issue_date = date(2025, 1, 1)
    maturity_date = date(2028, 1, 1)
    settlement_date = date(2026, 1, 1)

    frequency = 2
    convention = DayCountConvention.ACTUAL_365_FIXED

    # BondX calculation
    bond = BondTerms(
        face_value=face_value,
        annual_coupon_rate=coupon_rate,
        issue_date=issue_date,
        maturity_date=maturity_date,
        coupon_frequency_per_year=frequency,
    )

    cashflows = generate_coupon_cashflows(
        bond=bond,
        convention=convention,
    )

    bondx_price = calculate_dirty_price(
        cashflows=cashflows,
        settlement_date=settlement_date,
        annual_yield=annual_yield,
        frequency=frequency,
        convention=convention,
    )

    # QuantLib reference calculation
    ql_issue_date = ql.Date(1, 1, 2025)
    ql_maturity_date = ql.Date(1, 1, 2028)
    ql_settlement_date = ql.Date(
        settlement_date.day,
        settlement_date.month,
        settlement_date.year,
    )

    calendar = ql.NullCalendar()
    day_counter = ql.Actual365Fixed()

    schedule = ql.Schedule(
        ql_issue_date,
        ql_maturity_date,
        ql.Period(ql.Semiannual),
        calendar,
        ql.Unadjusted,
        ql.Unadjusted,
        ql.DateGeneration.Forward,
        False,
    )

    reference_bond = ql.FixedRateBond(
        0,
        float(face_value),
        schedule,
        [float(coupon_rate)],
        day_counter,
        ql.Unadjusted,
        100.0,
        ql_issue_date,
    )

    quantlib_price_per_100 = reference_bond.dirtyPrice(
        float(annual_yield),
        day_counter,
        ql.Compounded,
        ql.Semiannual,
        ql_settlement_date,
    )

    quantlib_price = (
        quantlib_price_per_100 * float(face_value) / 100.0
    )

    difference = abs(float(bondx_price) - quantlib_price)

    print("BondX semiannual price:", bondx_price)
    print("QuantLib semiannual price:", quantlib_price)
    print("Absolute difference:", difference)

    assert difference < 0.000001


def test_accrued_interest_and_clean_price_match_quantlib():
    face_value = Decimal("1000")
    coupon_rate = Decimal("0.05")
    annual_yield = Decimal("0.04")

    issue_date = date(2025, 1, 1)
    maturity_date = date(2028, 1, 1)
    settlement_date = date(2026, 4, 15)

    convention = DayCountConvention.ACTUAL_365_FIXED
    frequency = 2

    # BondX bond and cash flows
    bond = BondTerms(
        face_value=face_value,
        annual_coupon_rate=coupon_rate,
        issue_date=issue_date,
        maturity_date=maturity_date,
        coupon_frequency_per_year=frequency,
    )

    cashflows = generate_coupon_cashflows(
        bond=bond,
        convention=convention,
    )

    # Find the coupon period containing settlement
    active_cashflow = next(
        cf for cf in cashflows
        if cf.accrual_start <= settlement_date < cf.accrual_end
    )

    bondx_accrued = calculate_accrued_interest(
        active_cashflow,
        settlement_date,
        convention,
    )

    bondx_dirty = calculate_dirty_price(
        cashflows,
        settlement_date,
        annual_yield,
        frequency,
        convention,
    )

    bondx_clean = bondx_dirty - bondx_accrued

    # QuantLib reference
    ql_issue_date = ql.Date(1, 1, 2025)
    ql_maturity_date = ql.Date(1, 1, 2028)
    ql_settlement_date = ql.Date(15, 4, 2026)

    calendar = ql.NullCalendar()
    day_counter = ql.Actual365Fixed()

    schedule = ql.Schedule(
        ql_issue_date,
        ql_maturity_date,
        ql.Period(ql.Semiannual),
        calendar,
        ql.Unadjusted,
        ql.Unadjusted,
        ql.DateGeneration.Forward,
        False,
    )

    reference_bond = ql.FixedRateBond(
        0,
        float(face_value),
        schedule,
        [float(coupon_rate)],
        day_counter,
        ql.Unadjusted,
        100.0,
        ql_issue_date,
    )

    ql_accrued_per_100 = reference_bond.accruedAmount(
        ql_settlement_date
    )

    ql_dirty_per_100 = reference_bond.dirtyPrice(
        float(annual_yield),
        day_counter,
        ql.Compounded,
        ql.Semiannual,
        ql_settlement_date,
    )

    ql_clean_per_100 = reference_bond.cleanPrice(
        float(annual_yield),
        day_counter,
        ql.Compounded,
        ql.Semiannual,
        ql_settlement_date,
    )

    # Convert QuantLib quote values to face value 1,000
    scale = float(face_value) / 100.0

    ql_accrued = ql_accrued_per_100 * scale
    ql_dirty = ql_dirty_per_100 * scale
    ql_clean = ql_clean_per_100 * scale

    print("BondX accrued interest:", bondx_accrued)
    print("QuantLib accrued interest:", ql_accrued)
    print("BondX dirty price:", bondx_dirty)
    print("QuantLib dirty price:", ql_dirty)
    print("BondX clean price:", bondx_clean)
    print("QuantLib clean price:", ql_clean)

    assert abs(float(bondx_accrued) - ql_accrued) < 0.000001
    assert abs(float(bondx_dirty) - ql_dirty) < 0.000001
    assert abs(float(bondx_clean) - ql_clean) < 0.000001


def test_duration_and_convexity_match_quantlib_sensitivities():
    face_value = Decimal("1000")
    coupon_rate = Decimal("0.05")
    annual_yield = Decimal("0.04")

    issue_date = date(2025, 1, 1)
    maturity_date = date(2028, 1, 1)
    settlement_date = date(2026, 4, 15)

    frequency = 2
    convention = DayCountConvention.ACTUAL_365_FIXED

    # Build BondX bond and cash flows
    bond = BondTerms(
        face_value=face_value,
        annual_coupon_rate=coupon_rate,
        issue_date=issue_date,
        maturity_date=maturity_date,
        coupon_frequency_per_year=frequency,
    )

    cashflows = generate_coupon_cashflows(
        bond=bond,
        convention=convention,
    )

    # Calculate BondX risk metrics
    duration = calculate_duration(
        cashflows,
        settlement_date,
        annual_yield,
        frequency,
        convention,
    )

    convexity = calculate_convexity(
        cashflows,
        settlement_date,
        annual_yield,
        frequency,
        convention,
    )

    # Build equivalent QuantLib bond
    ql_issue_date = ql.Date(1, 1, 2025)
    ql_maturity_date = ql.Date(1, 1, 2028)
    ql_settlement_date = ql.Date(15, 4, 2026)

    calendar = ql.NullCalendar()
    day_counter = ql.Actual365Fixed()

    schedule = ql.Schedule(
        ql_issue_date,
        ql_maturity_date,
        ql.Period(ql.Semiannual),
        calendar,
        ql.Unadjusted,
        ql.Unadjusted,
        ql.DateGeneration.Forward,
        False,
    )

    reference_bond = ql.FixedRateBond(
        0,
        float(face_value),
        schedule,
        [float(coupon_rate)],
        day_counter,
        ql.Unadjusted,
        100.0,
        ql_issue_date,
    )

    # Calculate QuantLib prices at three nearby yields
    bump = 0.0001
    base_yield = float(annual_yield)

    def quantlib_price_at(yield_rate):
        return reference_bond.dirtyPrice(
            yield_rate,
            day_counter,
            ql.Compounded,
            ql.Semiannual,
            ql_settlement_date,
        )

    price_base = quantlib_price_at(base_yield)
    price_up = quantlib_price_at(base_yield + bump)
    price_down = quantlib_price_at(base_yield - bump)

    # Numerical modified duration from QuantLib prices
    numerical_modified_duration = -(
        (price_up - price_down)
        / (2 * bump * price_base)
    )

    # Numerical convexity from QuantLib prices
    numerical_convexity = (
        (price_up - 2 * price_base + price_down)
        / (bump ** 2 * price_base)
    )

    print("BondX modified duration:", duration.modified_duration)
    print(
        "QuantLib numerical modified duration:",
        numerical_modified_duration,
    )
    print("BondX convexity:", convexity)
    print("QuantLib numerical convexity:", numerical_convexity)

    assert abs(
        float(duration.modified_duration)
        - numerical_modified_duration
    ) < 0.0001

    assert abs(
        float(convexity)
        - numerical_convexity
    ) < 0.001



def test_short_first_stub_cashflows_match_quantlib():
    face_value = Decimal("1000")
    coupon_rate = Decimal("0.05")

    issue_date = date(2025, 2, 15)
    first_coupon_date = date(2025, 7, 15)
    maturity_date = date(2028, 1, 15)

    frequency = 2
    convention = DayCountConvention.ACTUAL_365_FIXED

    # BondX schedule and cash flows
    bond = BondTerms(
        face_value=face_value,
        annual_coupon_rate=coupon_rate,
        issue_date=issue_date,
        maturity_date=maturity_date,
        coupon_frequency_per_year=frequency,
    )

    bondx_cashflows = generate_coupon_cashflows(
        bond=bond,
        convention=convention,
        stub_type=StubType.SHORT_FIRST,
        rule=DateGenerationRule.BACKWARD,
    )

    # QuantLib reference schedule
    ql_issue = ql.Date(15, 2, 2025)
    ql_first_coupon = ql.Date(15, 7, 2025)
    ql_maturity = ql.Date(15, 1, 2028)

    calendar = ql.NullCalendar()
    day_counter = ql.Actual365Fixed()

    schedule = ql.Schedule(
        ql_issue,
        ql_maturity,
        ql.Period(ql.Semiannual),
        calendar,
        ql.Unadjusted,
        ql.Unadjusted,
        ql.DateGeneration.Backward,
        False,
        ql_first_coupon,
    )

    reference_bond = ql.FixedRateBond(
        0,
        float(face_value),
        schedule,
        [float(coupon_rate)],
        day_counter,
        ql.Unadjusted,
        100.0,
        ql_issue,
    )

    
# Aggregate QuantLib cash flows by payment date.
# QuantLib records coupon and redemption separately,
# while BondX combines them into one cash flow.

    quantlib_payments = {}

    for cf in reference_bond.cashflows():
        if cf.date() <= ql_issue:
            continue

        payment_date = date(
            cf.date().year(),
            cf.date().month(),
            cf.date().dayOfMonth(),
        )

        quantlib_payments[payment_date] = (
            quantlib_payments.get(payment_date, 0.0)
            + cf.amount()
        )

# Compare payment dates
    bondx_dates = [
        cf.payment_date for cf in bondx_cashflows
    ]

    quantlib_dates = sorted(quantlib_payments.keys())

    assert bondx_dates == quantlib_dates

# Compare combined payment amounts
    assert len(bondx_cashflows) == len(quantlib_payments)

    for bondx_cf in bondx_cashflows:
        quantlib_amount = quantlib_payments[bondx_cf.payment_date]

        difference = abs(
            float(bondx_cf.total_amount) - quantlib_amount
        )

        assert difference < 0.000001


def test_short_last_stub_cashflows_match_quantlib():
    face_value = Decimal("1000")
    coupon_rate = Decimal("0.05")

    issue_date = date(2025, 1, 15)
    penultimate_coupon_date = date(2028, 1, 15)
    maturity_date = date(2028, 2, 15)

    frequency = 2
    convention = DayCountConvention.ACTUAL_365_FIXED

    # BondX schedule and cash flows
    bond = BondTerms(
        face_value=face_value,
        annual_coupon_rate=coupon_rate,
        issue_date=issue_date,
        maturity_date=maturity_date,
        coupon_frequency_per_year=frequency,
    )

    bondx_cashflows = generate_coupon_cashflows(
        bond=bond,
        convention=convention,
        stub_type=StubType.SHORT_LAST,
        rule=DateGenerationRule.FORWARD,
        penultimate_coupon_date=penultimate_coupon_date,
    )

    # QuantLib reference schedule
    ql_issue = ql.Date(15, 1, 2025)
    ql_penultimate = ql.Date(15, 1, 2028)
    ql_maturity = ql.Date(15, 2, 2028)

    calendar = ql.NullCalendar()
    day_counter = ql.Actual365Fixed()

    schedule = ql.Schedule(
        ql_issue,
        ql_maturity,
        ql.Period(ql.Semiannual),
        calendar,
        ql.Unadjusted,
        ql.Unadjusted,
        ql.DateGeneration.Forward,
        False,
        ql.Date(),
        ql_penultimate,
    )

    reference_bond = ql.FixedRateBond(
        0,
        float(face_value),
        schedule,
        [float(coupon_rate)],
        day_counter,
        ql.Unadjusted,
        100.0,
        ql_issue,
    )

    # Aggregate QuantLib payments by date
    quantlib_payments = {}

    for cf in reference_bond.cashflows():
        if cf.date() <= ql_issue:
            continue

        payment_date = date(
            cf.date().year(),
            cf.date().month(),
            cf.date().dayOfMonth(),
        )

        quantlib_payments[payment_date] = (
            quantlib_payments.get(payment_date, 0.0)
            + cf.amount()
        )

    # Compare payment dates
    bondx_dates = [
        cf.payment_date for cf in bondx_cashflows
    ]

    assert bondx_dates == sorted(quantlib_payments.keys())

    # Compare combined payment amounts
    for bondx_cf in bondx_cashflows:
        quantlib_amount = quantlib_payments[bondx_cf.payment_date]

        difference = abs(
            float(bondx_cf.total_amount) - quantlib_amount
        )

        assert difference < 0.000001

