
import csv
from datetime import date
from decimal import Decimal

import pytest

from bondx.market_data.csv_loader import load_market_quotes



def write_csv(path, rows, columns=None):
    if columns is None:
        columns = [
            "instrument_id",
            "observation_date",
            "clean_price",
            "annual_yield",
            "trading_volume",
        ]

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=columns,
            extrasaction="ignore",
        )
        writer.writeheader()
        writer.writerows(rows)


def valid_row():
    return {
        "instrument_id": "BOND-001",
        "observation_date": "2026-01-15",
        "clean_price": "98.75",
        "annual_yield": "0.0525",
        "trading_volume": "1000",
    }


def test_loads_valid_csv(tmp_path):
    path = tmp_path / "quotes.csv"
    write_csv(path, [valid_row()])

    quotes = load_market_quotes(path)

    assert len(quotes) == 1
    assert quotes[0].instrument_id == "BOND-001"
    assert quotes[0].observation_date == date(2026, 1, 15)
    assert quotes[0].clean_price == Decimal("98.75")
    assert quotes[0].annual_yield == Decimal("0.0525")
    assert quotes[0].trading_volume == 1000


def test_returns_immutable_tuple(tmp_path):
    path = tmp_path / "quotes.csv"
    write_csv(path, [valid_row()])

    quotes = load_market_quotes(path)

    assert isinstance(quotes, tuple)


def test_rejects_empty_csv(tmp_path):
    path = tmp_path / "quotes.csv"
    path.write_text("", encoding="utf-8")

    with pytest.raises(ValueError, match="header"):
        load_market_quotes(path)


def test_rejects_missing_columns(tmp_path):
    path = tmp_path / "quotes.csv"
    write_csv(
        path,
        [valid_row()],
        columns=["instrument_id", "clean_price"],
    )

    with pytest.raises(ValueError, match="columns"):
        load_market_quotes(path)


def test_rejects_empty_records(tmp_path):
    path = tmp_path / "quotes.csv"
    write_csv(path, [])

    with pytest.raises(ValueError, match="no market quote"):
        load_market_quotes(path)


@pytest.mark.parametrize(
    "field,value",
    [
        ("observation_date", "not-a-date"),
        ("clean_price", "invalid"),
        ("annual_yield", "invalid"),
        ("trading_volume", "invalid"),
    ],
)
def test_rejects_malformed_values(tmp_path, field, value):
    path = tmp_path / "quotes.csv"
    row = valid_row()
    row[field] = value
    write_csv(path, [row])

    with pytest.raises(ValueError, match="row 2"):
        load_market_quotes(path)


def test_rejects_negative_trading_volume(tmp_path):
    path = tmp_path / "quotes.csv"
    row = valid_row()
    row["trading_volume"] = "-10"
    write_csv(path, [row])

    with pytest.raises(ValueError, match="row 2"):
        load_market_quotes(path)


def test_rejects_duplicate_instrument_and_date(tmp_path):
    path = tmp_path / "quotes.csv"

    first = valid_row()
    second = valid_row()
    second["clean_price"] = "99.25"

    write_csv(path, [first, second])

    with pytest.raises(ValueError, match="duplicate"):
        load_market_quotes(path)


def test_allows_same_instrument_on_different_dates(tmp_path):
    path = tmp_path / "quotes.csv"

    first = valid_row()
    second = valid_row()
    second["observation_date"] = "2026-01-16"

    write_csv(path, [first, second])

    quotes = load_market_quotes(path)

    assert len(quotes) == 2
    assert quotes[0].instrument_id == quotes[1].instrument_id
    assert quotes[0].observation_date != quotes[1].observation_date
