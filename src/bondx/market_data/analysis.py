
from dataclasses import dataclass
from pathlib import Path
from decimal import Decimal

from bondx.analytics.elasticity import calculate_price_elasticity
from bondx.market_data.csv_loader import load_market_quotes
from bondx.market_data.demand_loader import load_demand_observations
from bondx.market_data.models import MarketQuote


@dataclass(frozen=True)
class MarketDataAnalysis:
    market_quotes: tuple[MarketQuote, ...]
    demand_observation_count: int
    price_elasticity: Decimal


def analyze_market_data(
    market_quotes_path: str | Path,
    demand_data_path: str | Path,
) -> MarketDataAnalysis:
    quotes = load_market_quotes(market_quotes_path)
    demand_observations = load_demand_observations(demand_data_path)

    elasticity = calculate_price_elasticity(
        demand_observations[0],
        demand_observations[-1],
    )

    return MarketDataAnalysis(
        market_quotes=quotes,
        demand_observation_count=len(demand_observations),
        price_elasticity=elasticity,
    )
