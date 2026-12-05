
from datetime import date
from decimal import Decimal

import pandas as pd
import streamlit as st

from bondx.core.models import BondTerms
from bondx.conventions.day_count import DayCountConvention
from bondx.analytics.cashflows import generate_coupon_cashflows
from bondx.analytics.pricing import calculate_bond_valuation
from bondx.analytics.risk import calculate_duration, calculate_convexity
from bondx.analytics.ytm import calculate_ytm
from bondx.analytics.elasticity import (
    DemandObservation,
    calculate_price_elasticity,
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="BondX | Bond Analytics",
    page_icon="📈",
    layout="wide",
)

st.title("📈 BondX")
st.caption("Deterministic Bond Pricing & Fixed-Income Analytics")
st.divider()


# --------------------------------------------------
# SIDEBAR - BOND INPUTS
# --------------------------------------------------

st.sidebar.header("Bond Configuration")

today = date.today()

face_value = st.sidebar.number_input(
    "Face Value",
    min_value=1.0,
    value=10000.0,
    step=1000.0,
)

coupon_rate = st.sidebar.number_input(
    "Annual Coupon Rate (%)",
    min_value=0.0,
    value=8.0,
    step=0.25,
)

annual_yield_percent = st.sidebar.number_input(
    "Annual Yield (%)",
    min_value=-199.99,
    value=8.0,
    step=0.25,
)

issue_date = st.sidebar.date_input(
    "Issue Date",
    value=date(today.year - 3, 1, 1),
)

maturity_date = st.sidebar.date_input(
    "Maturity Date",
    value=date(today.year + 4, 1, 1),
)

settlement_date = st.sidebar.date_input(
    "Settlement Date",
    value=today,
)

frequency = st.sidebar.selectbox(
    "Coupon Frequency",
    options=[1, 2, 3, 4, 6, 12],
    format_func=lambda x: {
        1: "Annual",
        2: "Semiannual",
        3: "Every 4 Months",
        4: "Quarterly",
        6: "Bimonthly",
        12: "Monthly",
    }[x],
)

convention = st.sidebar.selectbox(
    "Day Count Convention",
    options=list(DayCountConvention),
    format_func=lambda x: x.value.upper().replace("_", "/"),
)

st.sidebar.divider()

calculate_button = st.sidebar.button(
    "Calculate Bond Valuation",
    type="primary",
    use_container_width=True,
)


# --------------------------------------------------
# BOND CALCULATION
# --------------------------------------------------

if calculate_button:
    try:
        if issue_date >= maturity_date:
            raise ValueError(
                "Issue date must be before maturity date."
            )

        if not issue_date <= settlement_date < maturity_date:
            raise ValueError(
                "Settlement date must be on or after issue date "
                "and before maturity date."
            )

        coupon_decimal = (
            Decimal(str(coupon_rate)) / Decimal("100")
        )

        yield_decimal = (
            Decimal(str(annual_yield_percent)) / Decimal("100")
        )

        face_decimal = Decimal(str(face_value))

        bond = BondTerms(
            face_value=face_decimal,
            annual_coupon_rate=coupon_decimal,
            issue_date=issue_date,
            maturity_date=maturity_date,
            coupon_frequency_per_year=frequency,
        )

        cashflows = generate_coupon_cashflows(
            bond=bond,
            convention=convention,
        )

        valuation = calculate_bond_valuation(
            cashflows=cashflows,
            settlement_date=settlement_date,
            annual_yield=yield_decimal,
            frequency=frequency,
            convention=convention,
        )

        duration = calculate_duration(
            cashflows=cashflows,
            settlement_date=settlement_date,
            annual_yield=yield_decimal,
            frequency=frequency,
            convention=convention,
        )

        convexity = calculate_convexity(
            cashflows=cashflows,
            settlement_date=settlement_date,
            annual_yield=yield_decimal,
            frequency=frequency,
            convention=convention,
        )

        st.session_state["bondx_results"] = {
            "bond": bond,
            "cashflows": cashflows,
            "valuation": valuation,
            "duration": duration,
            "convexity": convexity,
            "settlement_date": settlement_date,
            "frequency": frequency,
            "convention": convention,
            "annual_yield": yield_decimal,
        }

    except (ValueError, TypeError, ArithmeticError) as error:
        st.error(f"Calculation error: {error}")
        st.session_state.pop("bondx_results", None)


# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

results = st.session_state.get("bondx_results")

if results:

    valuation = results["valuation"]
    duration = results["duration"]
    convexity = results["convexity"]
    cashflows = results["cashflows"]
    bond = results["bond"]

    st.subheader("Bond Valuation")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Clean Price",
        f"{valuation.clean_price:,.2f}",
    )

    col2.metric(
        "Dirty Price",
        f"{valuation.dirty_price:,.2f}",
    )

    col3.metric(
        "Accrued Interest",
        f"{valuation.accrued_interest:,.2f}",
    )

    st.divider()

    # --------------------------------------------------
    # RISK ANALYTICS
    # --------------------------------------------------

    st.subheader("Interest Rate Risk")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Macaulay Duration",
        f"{duration.macaulay_duration:.4f} years",
    )

    col2.metric(
        "Modified Duration",
        f"{duration.modified_duration:.4f} years",
    )

    col3.metric(
        "Convexity",
        f"{convexity:.4f}",
    )

    st.divider()

    # --------------------------------------------------
    # BOND DETAILS
    # --------------------------------------------------

    st.subheader("Bond Details")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Face Value",
        f"{bond.face_value:,.2f}",
    )

    col2.metric(
        "Coupon Rate",
        f"{bond.annual_coupon_rate * 100:.2f}%",
    )

    col3.metric(
        "Coupon Frequency",
        str(results["frequency"]),
    )

    col4.metric(
        "Cash Flows",
        str(len(cashflows)),
    )

    st.caption(
        f"Settlement: {results['settlement_date']} | "
        f"Day Count: {results['convention'].value}"
    )

    st.divider()

    # --------------------------------------------------
    # CASH FLOW SCHEDULE
    # --------------------------------------------------

    st.subheader("Cash Flow Schedule")

    cashflow_rows = []

    for index, cf in enumerate(cashflows, start=1):

        if cf.payment_date <= results["settlement_date"]:
            continue

        cashflow_rows.append(
            {
                "Payment #": index,
                "Accrual Start": cf.accrual_start,
                "Accrual End": cf.accrual_end,
                "Payment Date": cf.payment_date,
                "Year Fraction": float(cf.year_fraction),
                "Coupon Amount": float(cf.coupon_amount),
                "Principal Amount": float(cf.principal_amount),
                "Total Payment": float(cf.total_amount),
            }
        )

    if cashflow_rows:

        st.dataframe(
            cashflow_rows,
            use_container_width=True,
            hide_index=True,
        )

        # --------------------------------------------------
        # CASH FLOW CHART
        # --------------------------------------------------

        st.subheader("Cash Flow Visualization")

        chart_data = pd.DataFrame(cashflow_rows)

        chart_data = chart_data.set_index("Payment Date")

        st.bar_chart(
            chart_data[
                ["Coupon Amount", "Principal Amount"]
            ]
        )

    else:
        st.info("No future cash flows are available.")

    st.divider()

    # --------------------------------------------------
    # YIELD TO MATURITY
    # --------------------------------------------------

    st.subheader("Yield to Maturity Calculator")

    st.write(
        "Calculate the annual yield implied by a market dirty price."
    )

    market_price = st.number_input(
        "Market Dirty Price",
        min_value=0.01,
        value=float(valuation.dirty_price),
        step=100.0,
        key="market_dirty_price",
    )

    if st.button("Calculate YTM", type="primary"):

        try:
            calculated_ytm = calculate_ytm(
                cashflows=cashflows,
                settlement_date=results["settlement_date"],
                market_dirty_price=Decimal(str(market_price)),
                frequency=results["frequency"],
                convention=results["convention"],
            )

            st.success(
                f"Calculated YTM: {calculated_ytm * 100:.4f}%"
            )

        except (ValueError, TypeError, ArithmeticError) as error:
            st.error(f"YTM calculation failed: {error}")

    st.divider()

    # --------------------------------------------------
    # PRICE ELASTICITY
    # --------------------------------------------------

    st.subheader("Price Elasticity of Demand")

    st.write(
        "Enter two market observations to calculate midpoint "
        "price elasticity."
    )

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("**Observation 1**")

        price_1 = st.number_input(
            "Market Price 1",
            min_value=0.01,
            value=100.0,
            key="price_1",
        )

        quantity_1 = st.number_input(
            "Quantity Demanded 1",
            min_value=0.01,
            value=1000.0,
            key="quantity_1",
        )

    with col2:

        st.markdown("**Observation 2**")

        price_2 = st.number_input(
            "Market Price 2",
            min_value=0.01,
            value=110.0,
            key="price_2",
        )

        quantity_2 = st.number_input(
            "Quantity Demanded 2",
            min_value=0.01,
            value=800.0,
            key="quantity_2",
        )

    if st.button("Calculate Price Elasticity"):

        try:
            observation_1 = DemandObservation(
                market_price=Decimal(str(price_1)),
                quantity_demanded=Decimal(str(quantity_1)),
            )

            observation_2 = DemandObservation(
                market_price=Decimal(str(price_2)),
                quantity_demanded=Decimal(str(quantity_2)),
            )

            elasticity = calculate_price_elasticity(
                observation_1,
                observation_2,
            )

            st.metric(
                "Price Elasticity",
                f"{elasticity:.4f}",
            )

            if elasticity < 0:
                st.caption(
                    "Negative elasticity: demand decreases "
                    "as price rises."
                )

            elif elasticity > 0:
                st.caption(
                    "Positive elasticity: demand increases "
                    "as price rises."
                )

            else:
                st.caption(
                    "Zero elasticity: no measured quantity change."
                )

        except (ValueError, TypeError) as error:
            st.error(
                f"Elasticity calculation failed: {error}"
            )

else:

    st.info(
        "Enter your bond details in the sidebar and click "
        "'Calculate Bond Valuation' to begin."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "BondX | Deterministic, high-precision bond pricing engine"
)
