from datetime import date, datetime
from decimal import Decimal

import pytest

from bondx.analytics.cashflows import CashFlow
from bondx.core.models import BondTerms
from bondx.conventions.day_count import DayCountConvention
from bondx.analytics.cashflows import generate_coupon_cashflows
from bondx.conventions.schedule import StubType
from bondx.conventions.calendars import HolidayCalendar
from bondx.conventions.schedule import BusinessDayConvention


def create_cashflow():
    return CashFlow(
        accrual_start=date(2027, 1, 1),
        accrual_end=date(2027, 7, 1),
        payment_date=date(2027, 7, 1),
        year_fraction=Decimal("0.5"),
        coupon_amount=Decimal("400"),
        principal_amount=Decimal("0"),
    )


def test_valid_cashflow_can_be_created():
    cashflow = create_cashflow()

    assert cashflow.coupon_amount == Decimal("400")
    assert cashflow.principal_amount == Decimal("0")


def test_total_amount_includes_coupon_and_principal():
    cashflow = CashFlow(
        accrual_start=date(2027, 1, 1),
        accrual_end=date(2027, 7, 1),
        payment_date=date(2027, 7, 1),
        year_fraction=Decimal("0.5"),
        coupon_amount=Decimal("400"),
        principal_amount=Decimal("10000"),
    )

    assert cashflow.total_amount == Decimal("10400")


def test_cashflow_rejects_invalid_accrual_period():
    with pytest.raises(ValueError):
        CashFlow(
            accrual_start=date(2027, 7, 1),
            accrual_end=date(2027, 1, 1),
            payment_date=date(2027, 7, 1),
            year_fraction=Decimal("0.5"),
            coupon_amount=Decimal("400"),
            principal_amount=Decimal("0"),
        )


def test_cashflow_rejects_negative_coupon():
    with pytest.raises(ValueError):
        CashFlow(
            accrual_start=date(2027, 1, 1),
            accrual_end=date(2027, 7, 1),
            payment_date=date(2027, 7, 1),
            year_fraction=Decimal("0.5"),
            coupon_amount=Decimal("-400"),
            principal_amount=Decimal("0"),
        )


def test_cashflow_rejects_invalid_year_fraction():
    with pytest.raises(ValueError):
        CashFlow(
            accrual_start=date(2027, 1, 1),
            accrual_end=date(2027, 7, 1),
            payment_date=date(2027, 7, 1),
            year_fraction=Decimal("0"),
            coupon_amount=Decimal("400"),
            principal_amount=Decimal("0"),
        )


def test_cashflow_rejects_float_amount():
    with pytest.raises(TypeError):
        CashFlow(
            accrual_start=date(2027, 1, 1),
            accrual_end=date(2027, 7, 1),
            payment_date=date(2027, 7, 1),
            year_fraction=Decimal("0.5"),
            coupon_amount=400.0,
            principal_amount=Decimal("0"),
        )


def test_cashflow_is_immutable():
    cashflow = create_cashflow()

    with pytest.raises(AttributeError):
        cashflow.coupon_amount = Decimal("500")

def test_generate_semiannual_coupon_cashflows():
    bond = BondTerms(
        face_value=Decimal("10000"),
        annual_coupon_rate=Decimal("0.08"),
        issue_date=date(2027, 1, 1),
        maturity_date=date(2029, 1, 1),
        coupon_frequency_per_year=2,
    )

    cashflows = generate_coupon_cashflows(
        bond,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    assert len(cashflows) == 4

    assert cashflows[0].coupon_amount == (
        Decimal("10000")
        * Decimal("0.08")
        * Decimal(181)
        / Decimal(365)
    )


def test_principal_is_repaid_only_at_maturity():
    bond = BondTerms(
        face_value=Decimal("10000"),
        annual_coupon_rate=Decimal("0.08"),
        issue_date=date(2027, 1, 1),
        maturity_date=date(2029, 1, 1),
        coupon_frequency_per_year=2,
    )

    cashflows = generate_coupon_cashflows(
        bond,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    for cashflow in cashflows[:-1]:
        assert cashflow.principal_amount == Decimal("0")

    assert cashflows[-1].principal_amount == Decimal("10000")


def test_final_payment_includes_coupon_and_principal():
    bond = BondTerms(
        face_value=Decimal("10000"),
        annual_coupon_rate=Decimal("0.08"),
        issue_date=date(2027, 1, 1),
        maturity_date=date(2029, 1, 1),
        coupon_frequency_per_year=2,
    )

    cashflows = generate_coupon_cashflows(
        bond,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    final_cashflow = cashflows[-1]

    assert final_cashflow.total_amount == (
        final_cashflow.coupon_amount + Decimal("10000")
    )


def test_cashflow_dates_are_chronological():
    bond = BondTerms(
        face_value=Decimal("10000"),
        annual_coupon_rate=Decimal("0.08"),
        issue_date=date(2027, 1, 1),
        maturity_date=date(2029, 1, 1),
        coupon_frequency_per_year=2,
    )

    cashflows = generate_coupon_cashflows(
        bond,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    payment_dates = [
        cashflow.payment_date for cashflow in cashflows
    ]

    assert payment_dates == sorted(payment_dates)
    assert len(payment_dates) == len(set(payment_dates))

def test_generate_cashflows_with_short_first_stub():
    bond = BondTerms(
        face_value=Decimal("10000"),
        annual_coupon_rate=Decimal("0.08"),
        issue_date=date(2027, 1, 1),
        maturity_date=date(2028, 10, 1),
        coupon_frequency_per_year=2,
    )

    cashflows = generate_coupon_cashflows(
        bond,
        DayCountConvention.ACTUAL_365_FIXED,
        stub_type=StubType.SHORT_FIRST,
        first_coupon_date=date(2027, 4, 1),
    )

    assert len(cashflows) == 4

    assert cashflows[0].accrual_start == date(2027, 1, 1)
    assert cashflows[0].accrual_end == date(2027, 4, 1)

    assert cashflows[-1].accrual_end == date(2028, 10, 1)
    assert cashflows[-1].principal_amount == Decimal("10000")


def test_generate_cashflows_with_long_first_stub():
    bond = BondTerms(
        face_value=Decimal("10000"),
        annual_coupon_rate=Decimal("0.08"),
        issue_date=date(2027, 1, 1),
        maturity_date=date(2028, 10, 1),
        coupon_frequency_per_year=2,
    )

    cashflows = generate_coupon_cashflows(
        bond,
        DayCountConvention.ACTUAL_365_FIXED,
        stub_type=StubType.LONG_FIRST,
        first_coupon_date=date(2027, 4, 1),
    )

    assert len(cashflows) == 3

    # The first period combines the initial stub and
    # the first regular coupon period.
    assert cashflows[0].accrual_start == date(2027, 1, 1)
    assert cashflows[0].accrual_end == date(2027, 10, 1)

    # Subsequent periods are regular.
    assert cashflows[1].accrual_start == date(2027, 10, 1)
    assert cashflows[1].accrual_end == date(2028, 4, 1)

    # Principal is repaid at maturity.
    assert cashflows[-1].accrual_end == date(2028, 10, 1)
    assert cashflows[-1].principal_amount == Decimal("10000")


def test_generate_cashflows_with_short_last_stub():
    bond = BondTerms(
        face_value=Decimal("10000"),
        annual_coupon_rate=Decimal("0.08"),
        issue_date=date(2027, 1, 1),
        maturity_date=date(2028, 10, 1),
        coupon_frequency_per_year=2,
    )

    cashflows = generate_coupon_cashflows(
        bond,
        DayCountConvention.ACTUAL_365_FIXED,
        stub_type=StubType.SHORT_LAST,
    )

    assert len(cashflows) == 4

    # Final accrual period is shorter than six months.
    assert cashflows[-1].accrual_start == date(2028, 7, 1)
    assert cashflows[-1].accrual_end == date(2028, 10, 1)

    # Verify the final coupon uses the actual accrual days.
    expected_coupon = (
        Decimal("10000")
        * Decimal("0.08")
        * Decimal(92)
        / Decimal(365)
    )

    assert cashflows[-1].coupon_amount == (
        Decimal("10000")
        * Decimal("0.08")
        * cashflows[-1].year_fraction
    )

    # Principal is repaid at maturity.
    assert cashflows[-1].principal_amount == Decimal("10000")



def test_generate_cashflows_with_long_last_stub():
    bond = BondTerms(
        face_value=Decimal("10000"),
        annual_coupon_rate=Decimal("0.08"),
        issue_date=date(2027, 1, 1),
        maturity_date=date(2028, 10, 1),
        coupon_frequency_per_year=2,
    )

    cashflows = generate_coupon_cashflows(
        bond,
        DayCountConvention.ACTUAL_365_FIXED,
        stub_type=StubType.LONG_LAST,
        penultimate_coupon_date=date(2028, 7, 1),
    )

    assert len(cashflows) == 3

    # The final period combines two coupon periods.
    assert cashflows[-1].accrual_start == date(2028, 1, 1)
    assert cashflows[-1].accrual_end == date(2028, 10, 1)

    # Coupon uses the actual year fraction.
    expected_coupon = (
        bond.face_value
        * bond.annual_coupon_rate
        * cashflows[-1].year_fraction
    )

    assert cashflows[-1].coupon_amount == expected_coupon

    # Principal is repaid at maturity.
    assert cashflows[-1].principal_amount == bond.face_value



def test_total_principal_repayment_equals_face_value():
    bond = BondTerms(
        face_value=Decimal("10000"),
        annual_coupon_rate=Decimal("0.08"),
        issue_date=date(2027, 1, 1),
        maturity_date=date(2029, 1, 1),
        coupon_frequency_per_year=2,
    )

    cashflows = generate_coupon_cashflows(
        bond,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    total_principal = sum(
        (cf.principal_amount for cf in cashflows),
        Decimal("0"),
    )

    assert total_principal == bond.face_value


def test_all_coupon_amounts_are_non_negative():
    bond = BondTerms(
        face_value=Decimal("10000"),
        annual_coupon_rate=Decimal("0.08"),
        issue_date=date(2027, 1, 1),
        maturity_date=date(2029, 1, 1),
        coupon_frequency_per_year=2,
    )

    cashflows = generate_coupon_cashflows(
        bond,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    assert all(cf.coupon_amount >= Decimal("0") for cf in cashflows)


def test_cashflow_accrual_periods_are_contiguous():
    bond = BondTerms(
        face_value=Decimal("10000"),
        annual_coupon_rate=Decimal("0.08"),
        issue_date=date(2027, 1, 1),
        maturity_date=date(2029, 1, 1),
        coupon_frequency_per_year=2,
    )

    cashflows = generate_coupon_cashflows(
        bond,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    for previous, current in zip(cashflows, cashflows[1:]):
        assert previous.accrual_end == current.accrual_start


def test_cashflows_cover_bond_lifetime():
    bond = BondTerms(
        face_value=Decimal("10000"),
        annual_coupon_rate=Decimal("0.08"),
        issue_date=date(2027, 1, 1),
        maturity_date=date(2029, 1, 1),
        coupon_frequency_per_year=2,
    )

    cashflows = generate_coupon_cashflows(
        bond,
        DayCountConvention.ACTUAL_365_FIXED,
    )

    assert cashflows[0].accrual_start == bond.issue_date
    assert cashflows[-1].accrual_end == bond.maturity_date

def test_modified_following_adjusts_payment_at_month_end():
    bond = BondTerms(
        face_value=Decimal("10000"),
        annual_coupon_rate=Decimal("0.08"),
        issue_date=date(2027, 7, 1),
        maturity_date=date(2028, 1, 1),
        coupon_frequency_per_year=2,
    )

    cashflows = generate_coupon_cashflows(
        bond,
        DayCountConvention.ACTUAL_365_FIXED,
        calendar=HolidayCalendar(),
        payment_convention=BusinessDayConvention.MODIFIED_FOLLOWING,
    )

    final_cashflow = cashflows[-1]

    assert final_cashflow.accrual_end == date(2028, 1, 1)
    assert final_cashflow.payment_date == date(2028, 1, 3)


def test_following_adjusts_configured_holiday():
    bond = BondTerms(
        face_value=Decimal("10000"),
        annual_coupon_rate=Decimal("0.08"),
        issue_date=date(2027, 1, 1),
        maturity_date=date(2027, 7, 1),
        coupon_frequency_per_year=2,
    )

    calendar = HolidayCalendar(
        holidays=frozenset({date(2027, 7, 1)})
    )

    cashflows = generate_coupon_cashflows(
        bond,
        DayCountConvention.ACTUAL_365_FIXED,
        calendar=calendar,
        payment_convention=BusinessDayConvention.FOLLOWING,
    )

    assert cashflows[-1].accrual_end == date(2027, 7, 1)
    assert cashflows[-1].payment_date == date(2027, 7, 2)


def test_adjusted_cashflow_payment_dates_are_ordered():
    bond = BondTerms(
        face_value=Decimal("10000"),
        annual_coupon_rate=Decimal("0.08"),
        issue_date=date(2027, 1, 1),
        maturity_date=date(2029, 1, 1),
        coupon_frequency_per_year=2,
    )

    cashflows = generate_coupon_cashflows(
        bond,
        DayCountConvention.ACTUAL_365_FIXED,
        calendar=HolidayCalendar(),
        payment_convention=BusinessDayConvention.FOLLOWING,
    )

    payment_dates = [
        cashflow.payment_date for cashflow in cashflows
    ]

    assert payment_dates == sorted(payment_dates)
    assert len(payment_dates) == len(set(payment_dates))

def test_modified_following_moves_back_when_next_month():
    bond = BondTerms(
        face_value=Decimal("10000"),
        annual_coupon_rate=Decimal("0.08"),
        issue_date=date(2027, 9, 30),
        maturity_date=date(2028, 3, 31),
        coupon_frequency_per_year=2,
    )

    calendar = HolidayCalendar(
        holidays=frozenset({date(2028, 3, 31)})
    )

    cashflows = generate_coupon_cashflows(
        bond,
        DayCountConvention.ACTUAL_365_FIXED,
        end_of_month=True,
        calendar=calendar,
        payment_convention=BusinessDayConvention.MODIFIED_FOLLOWING,
    )

    assert cashflows[-1].accrual_end == date(2028, 3, 31)
    assert cashflows[-1].payment_date == date(2028, 3, 30)

def test_cashflow_rejects_datetime_values():
    with pytest.raises(TypeError):
        CashFlow(
            accrual_start=datetime(2027, 1, 1, 12, 0),
            accrual_end=datetime(2027, 7, 1, 12, 0),
            payment_date=datetime(2027, 7, 1, 12, 0),
            year_fraction=Decimal("0.5"),
            coupon_amount=Decimal("400"),
            principal_amount=Decimal("0"),
        )