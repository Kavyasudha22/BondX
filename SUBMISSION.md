# Problem 1 – High-Precision Bond Pricing Engine

**Candidate Name:** Issarapu Kavya Sudha
**Institution & Roll Identifier:** VIT AP University | 23BCE9379
**GitHub Repository:** https://github.com/Kavyasudha22/BondX
**Target Commit Hash:** 5258237cab2c19b12e979778bf0b0fe0f114a8df

## 1. Problem Definition

Bond pricing involves more than discounting future coupon payments. Contractual terms, payment schedules, day-count conventions, settlement dates, and market observations can all affect the final valuation. Inconsistent calculations can produce misleading prices and risk estimates.

BondX addresses this problem through a deterministic bond valuation engine that handles contractual cash flows, market data, yield calculations, risk measures, and price elasticity of demand within one workflow.

## 2. Solution Approach and Use Case

The workflow follows these steps:

1. Load bond contractual details, market quotes, and demand observations from CSV files.
2. Validate input data and match market quotes with their corresponding instruments.
3. Generate coupon and principal payment schedules using supported bond conventions.
4. Calculate accrued interest, clean price, and dirty price.
5. Determine the yield implied by the observed market price.
6. Calculate duration and convexity to evaluate price sensitivity.
7. Estimate demand elasticity using the midpoint method.

The implementation separates contractual bond information from market observations, allowing market data to be updated without modifying bond definitions.

## 3. User Interface Design

BondX provides a command-line interface and an optional Streamlit dashboard. The command `python -m bondx` processes the supplied sample data and displays valuation and risk results. Users can also select an individual instrument using its ID.

The dashboard allows users to enter bond terms, select coupon frequencies and supported day-count conventions, and calculate bond valuation and risk metrics. It also displays cash-flow schedules, a cash-flow chart, yield to maturity, and price elasticity. The dashboard calls the existing BondX analytics functions rather than implementing a separate pricing engine.

## 4. System Architecture and Technical Approach

The application is organized into separate modules for core bond models, financial conventions, analytics, and market-data processing.

Python's `Decimal` arithmetic is used for financial calculations to reduce precision problems associated with binary floating-point numbers. Immutable data models help maintain validated bond terms during calculations.

Cash flows are discounted to determine bond value. Yield to maturity is obtained through a bounded numerical bisection solver. The risk module calculates Macaulay duration, modified duration, and convexity.

The market-data module reads quotes and demand observations from CSV files. Price elasticity is estimated using the midpoint formula. QuantLib is used separately in development tests to validate selected financial calculations.

## 5. Invariants, Concurrency and Edge Conditions

The implementation checks for invalid bond terms, unsupported coupon frequencies, duplicate market records, invalid dates, and missing instrument information.

The test suite verifies important financial relationships, including:

- Dirty price equals clean price plus accrued interest.
- Bond prices decrease as yield increases under tested conditions.
- Principal is included at maturity.
- Accrual periods remain contiguous.
- Repeated calculations produce deterministic results.

Schedule edge cases, including short and long coupon periods, are also tested. Concurrency is not currently implemented; the present workflow processes valuations sequentially.

## 6. Empirical Benchmarks and Performance Metrics

The current implementation has passed **294 automated tests** in the local Python virtual environment.

Observed local performance results include:

- 10,000 individual bond pricing operations: approximately 2.38 seconds, or 4,208 bonds per second.
- 5,000 portfolio pricing operations: approximately 8.13 seconds, or 615 bonds per second.

The default sample workflow successfully valued five instruments. Its sample demand dataset produced an elasticity estimate of approximately -6.513.

These results were obtained using Python 3.11 in a local Windows development environment. The sample bond, quote, and demand data are illustrative rather than live market observations. Performance figures are local measurements, not standardized production benchmarks.

## 7. Trade-Off Analysis and Scalability Limits

The project prioritizes deterministic calculations, validation, and maintainability over premature optimization. Decimal arithmetic provides clearer financial precision but can require more processing time than native floating-point operations.

CSV files keep the implementation simple and reproducible, although they are not suitable for large-scale concurrent market-data ingestion. At ten times the current portfolio workload, repeated object creation, sequential processing, and CSV input handling are likely areas for optimization.

Future improvements could include streaming data ingestion, controlled parallel valuation, caching reusable schedules, and profiling before introducing more complex infrastructure.

## 8. AI Assistance Audit Log

ChatGPT was used during development to discuss architecture, review implementation approaches, troubleshoot errors, and improve documentation.

One incorrect suggestion involved the expected value in a price-elasticity test. The initial expectation did not match the midpoint elasticity formula. The calculation was checked independently, the expected value was corrected, and the tests were rerun.

During QuantLib validation, a price comparison initially differed because QuantLib quoted prices per 100 of face value while BondX used a different face-value scale. The comparison was corrected by normalizing the price scale and aggregating equivalent cash flows by payment date.

AI assistance was treated as a development aid. Calculations, implementation changes, and test results were checked rather than accepted without verification.