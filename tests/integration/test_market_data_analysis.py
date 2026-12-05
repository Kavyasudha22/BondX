
from decimal import Decimal

from bondx.market_data.analysis import analyze_market_data


def test_analyze_market_data(tmp_path):
    market_dir = tmp_path / "market"
    demand_dir = tmp_path / "demand"

    market_dir.mkdir()
    demand_dir.mkdir()

    market_file = market_dir / "quotes.csv"
    demand_file = demand_dir / "demand.csv"

    market_file.write_text(
        "instrument_id,observation_date,clean_price,annual_yield,trading_volume\n"
        "BOND-001,2026-01-15,98.75,0.0525,1000\n"
        "BOND-002,2026-01-15,101.25,0.0475,2500\n",
        encoding="utf-8",
    )

    demand_file.write_text(
        "market_price,quantity_demanded\n"
        "95.00,1200\n"
        "97.00,1100\n"
        "99.00,950\n"
        "101.00,850\n"
        "103.00,700\n",
        encoding="utf-8",
    )

    result = analyze_market_data(market_file, demand_file)

    assert len(result.market_quotes) == 2
    assert result.demand_observation_count == 5
    assert isinstance(result.price_elasticity, Decimal)
    assert result.price_elasticity < Decimal("0")
