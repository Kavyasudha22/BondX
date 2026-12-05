# BondX — High-Precision Bond Pricing Engine

## About the Project

BondX is a Python-based bond pricing engine developed to make bond valuation and risk analysis more reliable, consistent, and transparent.

The project focuses on the financial calculations involved in fixed-income instruments, including coupon payment schedules, accrued interest, bond pricing, yield to maturity, and price sensitivity.

Rather than relying on approximate calculations, BondX uses Python's `Decimal` arithmetic to maintain precision throughout its core pricing operations. It also incorporates market data and contractual bond information to evaluate multiple bonds through a single execution workflow.

## What BondX Can Do

The current implementation includes:

- **Bond cash-flow generation:** Creates coupon and principal payment schedules based on bond terms, payment frequency, and supported schedule conventions.
- **Day-count conventions:** Supports Actual/Actual ISDA, Actual/360, Actual/365 Fixed, and 30/360 US.
- **Business-day adjustments:** Handles Following, Modified Following, and Preceding payment-date conventions.
- **Bond valuation:** Calculates clean price, dirty price, and accrued interest.
- **Yield to maturity:** Uses a deterministic numerical solver to calculate the yield implied by a bond's market price.
- **Risk analysis:** Calculates Macaulay duration, modified duration, and convexity.
- **Price elasticity:** Estimates the relationship between changes in market price and quantity demanded using the midpoint method.
- **Market data processing:** Reads market quotes, demand observations, and contractual bond details from CSV files.
- **Independent validation:** Uses QuantLib in the development test suite to compare selected financial calculations against an independent implementation.
- **Interactive dashboard:** Provides a Streamlit interface for entering bond details and viewing valuation, yield, risk, cash-flow, and price-elasticity results.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | Core application and financial calculations |
| Decimal | High-precision arithmetic |
| Pytest | Automated testing |
| QuantLib | Independent financial validation |
| Streamlit | Interactive dashboard |
| Pandas | Cash-flow table and chart presentation |
| CSV | Sample market and bond data |

## Project Structure

```text
BondX/
│
├── data/
│   ├── bonds/
│   ├── demand/
│   └── market/
│
├── src/
│   └── bondx/
│       ├── analytics/
│       ├── conventions/
│       ├── core/
│       ├── market_data/
│       └── __main__.py
│
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── invariants/
│   └── performance/
│
├── docs/
├── frontend/
│   └── app.py
├── README.md
├── SUBMISSION.md
├── pyproject.toml
└── requirements-dev.lock
```

## Getting Started

BondX requires Python 3.11 or later.

### 1. Clone the repository

```bash
git clone https://github.com/Kavyasudha22/BondX.git
cd BondX
```

### 2. Create a virtual environment

**Windows PowerShell:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install the project and development dependencies

Install the exact dependency versions specified in the lockfile:

```powershell
python -m pip install --require-hashes -r requirements-dev.lock
```

Install BondX in editable mode:

```powershell
python -m pip install --no-deps -e .
```

### 4. Install dashboard dependencies

The interactive dashboard is optional. Install its dependencies using:

```powershell
python -m pip install -e ".[dashboard]"
```

## Running BondX

Once the dependencies are installed, the sample workflow can be executed with a single command:

```powershell
python -m bondx
```

This loads the sample market quotes, demand observations, and bond contractual details. It then matches the available instruments and calculates their valuation and risk metrics.

To analyse one particular bond, provide its instrument ID:

```powershell
python -m bondx --instrument-id BOND-001
```

The input CSV files can also be changed using command-line arguments:

```powershell
python -m bondx --market data/market/sample_quotes.csv --demand data/demand/sample_demand.csv --bonds data/bonds/sample_bonds.csv
```

## Running the Dashboard

BondX includes an optional interactive dashboard for bond valuation and risk analysis.

Start the dashboard using:

```powershell
python -m streamlit run frontend/app.py
```

The dashboard allows users to enter bond terms, select supported day-count conventions and coupon frequencies, and calculate:

- Clean price, dirty price, and accrued interest
- Yield to maturity
- Macaulay and modified duration
- Convexity
- Price elasticity of demand
- Coupon and principal cash-flow schedules

The dashboard uses the existing BondX pricing and analytics functions rather than maintaining a separate pricing implementation.

## Running the Tests

Automated tests are an important part of the project because financial calculations need to remain consistent across different inputs and market conditions.

Run the complete test suite using:

```powershell
python -m pytest -v
```

The current implementation has successfully passed **294 automated tests**, covering unit tests, integration workflows, financial invariants, independent validation, and performance checks.

## Design Considerations

A few decisions guide the implementation of BondX:

- Financial calculations use decimal arithmetic to avoid unnecessary floating-point precision loss.
- Bond contractual terms and market observations are maintained separately.
- Invalid inputs and unsupported conventions are rejected rather than silently accepted.
- Pricing calculations are checked against financial invariants and selected QuantLib reference results.
- Performance tests cover both individual bond pricing and larger portfolio workloads.
- The dashboard calls the existing engine functions, keeping financial calculations separate from the presentation layer.

## Current Status

The core pricing engine, market-data integration, risk analytics, command-line workflow, and interactive dashboard have been implemented.

The project includes a pinned development dependency lockfile and has been tested in a Python virtual environment. The current automated test suite contains 294 passing tests.

Further work can focus on extending validation across additional bond conventions and improving the empirical evaluation of the pricing model.

## Repository

GitHub: https://github.com/Kavyasudha22/BondX

---

*BondX is an engineering project developed to explore accurate bond valuation, financial conventions, and fixed-income risk analysis using Python.*