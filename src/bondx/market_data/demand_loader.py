
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path

from bondx.analytics.elasticity import DemandObservation


REQUIRED_COLUMNS = (
    "market_price",
    "quantity_demanded",
)


def load_demand_observations(
    file_path: str | Path,
) -> tuple[DemandObservation, ...]:
    path = Path(file_path)
    observations = []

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
                observation = DemandObservation(
                    market_price=Decimal(row["market_price"].strip()),
                    quantity_demanded=Decimal(
                        row["quantity_demanded"].strip()
                    ),
                )
                observations.append(observation)

            except (ValueError, TypeError, InvalidOperation, AttributeError) as exc:
                raise ValueError(
                    f"Invalid demand observation at CSV row {row_number}: {exc}"
                ) from exc

    if len(observations) < 2:
        raise ValueError(
            "At least two demand observations are required"
        )

    return tuple(observations)
