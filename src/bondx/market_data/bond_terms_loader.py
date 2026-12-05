
import csv
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from bondx.conventions.day_count import DayCountConvention
from bondx.core.models import BondTerms


REQUIRED_COLUMNS = (
    "instrument_id",
    "face_value",
    "annual_coupon_rate",
    "issue_date",
    "maturity_date",
    "coupon_frequency_per_year",
    "day_count_convention",
)


@dataclass(frozen=True)
class BondInstrument:
    instrument_id: str
    terms: BondTerms
    day_count_convention: DayCountConvention

    def __post_init__(self) -> None:
        if not isinstance(self.instrument_id, str):
            raise TypeError("instrument_id must be a string")

        if not self.instrument_id.strip():
            raise ValueError("instrument_id cannot be empty")

        if not isinstance(self.terms, BondTerms):
            raise TypeError("terms must be a BondTerms instance")

        if not isinstance(
            self.day_count_convention, DayCountConvention
        ):
            raise TypeError(
                "day_count_convention must be a DayCountConvention"
            )


def load_bond_instruments(
    file_path: str | Path,
) -> tuple[BondInstrument, ...]:
    path = Path(file_path)

    instruments = []
    seen_ids = set()

    try:
        with path.open("r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)

            if tuple(reader.fieldnames or ()) != REQUIRED_COLUMNS:
                raise ValueError(
                    f"CSV columns must be exactly: {REQUIRED_COLUMNS}"
                )

            for row_number, row in enumerate(reader, start=2):
                try:
                    instrument_id = row["instrument_id"].strip()

                    if not instrument_id:
                        raise ValueError("instrument_id cannot be empty")

                    if instrument_id in seen_ids:
                        raise ValueError(
                            f"Duplicate instrument_id: {instrument_id}"
                        )

                    terms = BondTerms(
                        face_value=Decimal(row["face_value"]),
                        annual_coupon_rate=Decimal(
                            row["annual_coupon_rate"]
                        ),
                        issue_date=date.fromisoformat(row["issue_date"]),
                        maturity_date=date.fromisoformat(
                            row["maturity_date"]
                        ),
                        coupon_frequency_per_year=int(
                            row["coupon_frequency_per_year"]
                        ),
                    )

                    convention = DayCountConvention(
                        row["day_count_convention"]
                    )

                    instrument = BondInstrument(
                        instrument_id=instrument_id,
                        terms=terms,
                        day_count_convention=convention,
                    )

                    instruments.append(instrument)
                    seen_ids.add(instrument_id)

                except (
                    ValueError,
                    TypeError,
                    InvalidOperation,
                    KeyError,
                ) as exc:
                    raise ValueError(
                        f"Invalid bond data at CSV row {row_number}: {exc}"
                    ) from exc

    except OSError as exc:
        raise OSError(f"Cannot read bond data file: {path}") from exc

    if not instruments:
        raise ValueError("Bond data CSV contains no bond records")

    return tuple(instruments)
