
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from bondx.market_data.models import MarketQuote


REQUIRED_COLUMNS = (
    "instrument_id",
    "observation_date",
    "clean_price",
    "annual_yield",
    "trading_volume",
)



def load_market_quotes(file_path: str | Path) -> tuple[MarketQuote, ...]:
    path = Path(file_path)

    quotes = []
    seen_observations = set()

    with path.open("r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)

        if reader.fieldnames is None:
            raise ValueError("CSV file is empty or missing its header")

        if tuple(reader.fieldnames) != REQUIRED_COLUMNS:
            raise ValueError(
                f"CSV columns must be exactly: {REQUIRED_COLUMNS}"
            )

        for row_number, row in enumerate(reader, start=2):
            try:
                quote = MarketQuote(
                    instrument_id=row["instrument_id"].strip(),
                    observation_date=date.fromisoformat(
                        row["observation_date"].strip()
                    ),
                    clean_price=Decimal(row["clean_price"].strip()),
                    annual_yield=Decimal(row["annual_yield"].strip()),
                    trading_volume=int(row["trading_volume"].strip()),
                )

                observation_key = (
                    quote.instrument_id,
                    quote.observation_date,
                )

                if observation_key in seen_observations:
                    raise ValueError(
                        "duplicate instrument and observation date"
                    )

                seen_observations.add(observation_key)
                quotes.append(quote)

            except (
                ValueError,
                TypeError,
                InvalidOperation,
                AttributeError,
            ) as exc:
                raise ValueError(
                    f"Invalid market quote at CSV row {row_number}: {exc}"
                ) from exc

    if not quotes:
        raise ValueError("CSV file contains no market quote records")

    return tuple(quotes)
