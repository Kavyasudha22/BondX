
import argparse
from pathlib import Path

from bondx.analytics.market_valuation import analyze_bond_market_quote
from bondx.market_data.analysis import analyze_market_data
from bondx.market_data.bond_terms_loader import load_bond_instruments


def main() -> int:
    parser = argparse.ArgumentParser(
        description="BondX bond pricing and market analysis"
    )

    parser.add_argument(
        "--market",
        type=Path,
        default=Path("data/market/sample_quotes.csv"),
        help="Path to the market quotes CSV file",
    )

    parser.add_argument(
        "--demand",
        type=Path,
        default=Path("data/demand/sample_demand.csv"),
        help="Path to the demand observations CSV file",
    )

    parser.add_argument(
        "--bonds",
        type=Path,
        default=Path("data/bonds/sample_bonds.csv"),
        help="Path to the bond contractual terms CSV file",
    )

    parser.add_argument(
        "--instrument-id",
        type=str,
        help="Optional instrument ID to value",
    )

    args = parser.parse_args()

    try:
        # Load market quotes and demand observations
        market_result = analyze_market_data(
            market_quotes_path=args.market,
            demand_data_path=args.demand,
        )

        print("\n========== BondX Market Analysis ==========")
        print(f"Market quotes loaded: {len(market_result.market_quotes)}")
        print(
            "Demand observations loaded: "
            f"{market_result.demand_observation_count}"
        )
        print(f"Price elasticity: {market_result.price_elasticity}")

        # Load all contractual bond terms
        instruments = load_bond_instruments(args.bonds)

        # Select all bonds or one requested bond
        if args.instrument_id is None:
            selected_instruments = instruments
        else:
            selected_instruments = tuple(
                item
                for item in instruments
                if item.instrument_id == args.instrument_id
            )

            if not selected_instruments:
                parser.error(
                    f"No bond terms found for {args.instrument_id}"
                )

        # Index market quotes by instrument ID
        quotes_by_id = {
            quote.instrument_id: quote
            for quote in market_result.market_quotes
        }

        print("\n========== BondX Bond Valuations ==========")

        valued_count = 0

        for instrument in selected_instruments:
            quote = quotes_by_id.get(instrument.instrument_id)

            if quote is None:
                print(
                    f"Skipping {instrument.instrument_id}: "
                    "no matching market quote"
                )
                continue

            # Calculate bond valuation and risk metrics
            result = analyze_bond_market_quote(
                bond=instrument.terms,
                quote=quote,
                convention=instrument.day_count_convention,
            )

            valued_count += 1

            print(f"\nInstrument: {result.instrument_id}")
            print(
                f"Market clean price per 100: "
                f"{result.market_clean_price_per_100}"
            )
            print(
                f"Model clean price per 100: "
                f"{result.model_clean_price_per_100}"
            )
            print(
                f"Model dirty price per 100: "
                f"{result.model_dirty_price_per_100}"
            )
            print(
                f"Accrued interest per 100: "
                f"{result.accrued_interest_per_100}"
            )
            print(f"Quoted yield: {result.quoted_yield}")
            print(f"Implied YTM: {result.implied_ytm}")
            print(f"Macaulay duration: {result.macaulay_duration}")
            print(f"Modified duration: {result.modified_duration}")
            print(f"Convexity: {result.convexity}")
            print(
                f"Model minus market price: "
                f"{result.price_difference_per_100}"
            )

        print(f"\nBonds successfully valued: {valued_count}")
        print("==========================================")

        print("\n===========================================\n")

    except (OSError, ValueError, TypeError, ArithmeticError) as exc:
        parser.error(str(exc))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
