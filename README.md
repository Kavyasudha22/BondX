# BondX — High-Precision Bond Pricing Engine

## About the Project

BondX is a Python-based bond pricing engine built to make fixed-income valuation and risk analysis more accurate, consistent, and easier to understand.

The project brings together the main calculations involved in bond analysis, including coupon schedules, accrued interest, bond pricing, yield to maturity, and price sensitivity. It also works with market quotes and contractual bond information to analyse multiple instruments through a single execution workflow.

Accuracy is particularly important in financial calculations. For this reason, BondX uses Python's `Decimal` arithmetic throughout its core pricing operations to reduce the precision issues that can arise with ordinary floating-point calculations.

The aim is to provide a clear and reliable foundation for bond valuation while keeping financial calculations separate from data processing and user-interface components.

## What BondX Can Do

The current implementation covers the following functionality:

- **Coupon and principal cash flows:** Generates payment schedules based on bond terms, coupon frequency, and supported schedule conventions.
- **Day-count conventions:** Supports Actual/Actual ISDA, Actual/360, Actual/365 Fixed, and 30/360 US.
- **Business-day adjustments:** Applies Following, Modified Following, and Preceding payment-date conventions.
- **Bond valuation:** Calculates clean price, dirty price, and accrued interest.
- **Yield to maturity:** Uses a deterministic numerical solver to estimate the yield implied by a bond's market price.
- **Risk analysis:** Calculates Macaulay duration, modified duration, and convexity to help understand how bond prices respond to yield changes.
- **Price elasticity:** Estimates the relationship between changes in market price and quantity demanded using the midpoint method.
- **Market data processing:** Loads market quotes, demand observations, and contractual bond details from CSV files.
- **Independent validation:** Uses QuantLib in the development test suite to compare selected financial calculations against an independent implementation.
- **Interactive dashboard:** Provides a Streamlit interface where users can enter bond details and explore valuation, yield, risk, cash-flow, and elasticity results.

## Technology Stack

| Technology | How it is used |
|---|---|
| Python 3.11 | Main application and financial calculations |
| Decimal | High-precision financial arithmetic |
| Pytest | Automated testing |
| QuantLib | Independent validation of selected calculations |
| Streamlit | Interactive dashboard |
| Pandas | Cash-flow tables and chart presentation |
| CSV | Sample market data and bond inputs |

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
│
├── README.md
├── SUBMISSION.md
├── pyproject.toml
├── requirements-dev.lock
└── run.py
```

## Getting Started

BondX requires **Python 3.11 or later**.

### 1. Clone the repository

```bash
git clone https://github.com/Kavyasudha22/BondX.git
cd BondX
```

### 2. Run the complete workflow with one command

The easiest way to get started is to run:

```powershell
python run.py
```

The launcher takes care of the setup and execution steps automatically. If the project environment does not already exist, it creates one. It then installs the dependencies from the pinned lockfile with hash verification, installs BondX, and starts the sample workflow.

You do not need to activate the virtual environment or run the installation commands manually.

The launcher performs the following steps:

1. Checks that Python 3.11 or later is available.
2. Creates the `.venv` virtual environment when needed.
3. Installs the dependencies listed in `requirements-dev.lock`.
4. Verifies downloaded packages against their SHA-256 hashes.
5. Builds and installs BondX in editable mode.
6. Runs the sample market analysis and bond valuation workflow.

**Execution verification:** The complete launcher was tested on a fresh virtual environment. A subsequent measured execution completed in approximately 5.80 seconds on the development machine, comfortably below the three-minute execution limit.

### 3. Manual installation (optional)

If you prefer to configure the environment yourself, use the following commands.

**Windows PowerShell:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1

python -m pip install --require-hashes -r requirements-dev.lock
python -m pip install --no-deps --no-build-isolation -e .
```

The pinned lockfile keeps the development dependency versions consistent across installations.

## Running BondX

After installation, the sample workflow can also be started directly through the Python module:

```powershell
python -m bondx
```

This command reads the sample market quotes, demand observations, and contractual bond details. It matches the available instruments and calculates their valuation and risk metrics.

To analyse a particular instrument, provide its instrument ID:

```powershell
python -m bondx --instrument-id BOND-001
```

You can also specify different input files:

```powershell
python -m bondx --market data/market/sample_quotes.csv --demand data/demand/sample_demand.csv --bonds data/bonds/sample_bonds.csv
```

This makes it possible to run the analysis with different input datasets without changing the underlying pricing implementation.

## Running the Interactive Dashboard

BondX also includes an optional Streamlit dashboard for users who prefer working with an interactive interface.

Install the dashboard dependencies with:

```powershell
python -m pip install -e ".[dashboard]"
```

Then start the application:

```powershell
python -m streamlit run frontend/app.py
```

The dashboard allows users to enter bond details, including face value, coupon rate, issue date, maturity date, settlement date, coupon frequency, and day-count convention.

Once the inputs are provided, it displays:

- Clean price, dirty price, and accrued interest
- Yield to maturity
- Macaulay and modified duration
- Convexity
- Price elasticity of demand
- Coupon and principal payment schedules

The dashboard is designed as a presentation layer rather than a separate pricing system. It calls the existing BondX calculation functions, so the same financial logic is used by both the command-line workflow and the interactive interface.

## Running the Tests

Bond pricing calculations need to behave consistently across different inputs. Automated tests help check that individual functions and the complete workflow continue to produce expected results.

Run the test suite using:

```powershell
python -m pytest -v
```

The current implementation has passed **294 automated tests**.

The tests cover unit-level calculations, integration workflows, financial invariants, selected independent validation cases, and performance checks.

Some of the important properties verified include:

- Dirty price is consistent with clean price plus accrued interest.
- Bond valuation remains deterministic for repeated calculations with identical inputs.
- Principal repayment is included in the maturity cash flow.
- Coupon accrual periods remain contiguous.
- Bond prices move in the expected direction when yields change under the tested conditions.

## Design Considerations

A few principles guide the way BondX is implemented.

**Precision in financial calculations**

The core pricing logic uses `Decimal` arithmetic to avoid unnecessary floating-point precision loss.

**Separation of responsibilities**

Bond terms, market observations, financial calculations, and dashboard presentation are kept in separate parts of the project. This makes the engine easier to test and extend.

**Validation of inputs**

Invalid dates, unsupported conventions, and unsuitable inputs are rejected rather than silently converted into potentially misleading results.

**Consistency of calculations**

The same pricing and analytics functions are used across the command-line workflow and dashboard. Selected results are also compared against QuantLib during development testing.

**Performance and scalability**

The project includes tests and benchmarks for individual bond pricing and larger portfolio workloads. These provide a starting point for evaluating performance as the number of instruments increases.

## Current Project Status

The core pricing engine, cash-flow generation, market-data integration, valuation analytics, risk calculations, and command-line workflow have been implemented.

An interactive dashboard is also available for entering different bond terms and exploring the resulting calculations.

The project currently includes:

- A high-precision bond pricing implementation
- Support for four day-count conventions
- Business-day adjustment support
- Market-data processing using CSV inputs
- Yield, duration, convexity, and elasticity calculations
- A reusable command-line execution workflow
- A Streamlit dashboard
- A pinned development dependency lockfile
- 294 passing automated tests

The next stage of development can focus on broader validation against additional market conventions, more extensive stress testing, and further performance improvements.

## Repository

GitHub: https://github.com/Kavyasudha22/BondX

---

*BondX is an engineering project focused on applying precise numerical methods, financial conventions, and software testing practices to fixed-income valuation and risk analysis.*