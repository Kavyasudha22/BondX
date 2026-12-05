
import csv
from decimal import Decimal

import pytest

from bondx.market_data.demand_loader import load_demand_observations


def write_demand_csv(path, rows, columns=None):
    if columns is None:
        columns = ["market_price", "quantity_demanded"]

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=columns,
            extrasaction="ignore",
        )
        writer.writeheader()
        writer.writerows(rows)


def valid_rows():
    return [
        {
            "market_price": "95.00",
            "quantity_demanded": "1200",
        },
        {
            "market_price": "97.00",
            "quantity_demanded": "1100",
        },
    ]


def test_loads_valid_demand_observations(tmp_path):
    path = tmp_path / "demand.csv"
    write_demand_csv(path, valid_rows())

    observations = load_demand_observations(path)

    assert len(observations) == 2
    assert observations[0].market_price == Decimal("95.00")
    assert observations[0].quantity_demanded == Decimal("1200")


def test_returns_immutable_tuple(tmp_path):
    path = tmp_path / "demand.csv"
    write_demand_csv(path, valid_rows())

    observations = load_demand_observations(path)

    assert isinstance(observations, tuple)


def test_rejects_empty_csv(tmp_path):
    path = tmp_path / "demand.csv"
    path.write_text("", encoding="utf-8")

    with pytest.raises(ValueError, match="header"):
        load_demand_observations(path)


def test_rejects_missing_columns(tmp_path):
    path = tmp_path / "demand.csv"
    write_demand_csv(
        path,
        valid_rows(),
        columns=["market_price"],
    )

    with pytest.raises(ValueError, match="columns"):
        load_demand_observations(path)


def test_rejects_only_one_observation(tmp_path):
    path = tmp_path / "demand.csv"
    write_demand_csv(path, valid_rows()[:1])

    with pytest.raises(ValueError, match="At least two"):
        load_demand_observations(path)


@pytest.mark.parametrize(
    "field,value",
    [
        ("market_price", "invalid"),
        ("quantity_demanded", "invalid"),
    ],
)
def test_rejects_invalid_numeric_values(tmp_path, field, value):
    path = tmp_path / "demand.csv"
    rows = valid_rows()
    rows[0][field] = value
    write_demand_csv(path, rows)

    with pytest.raises(ValueError, match="row 2"):
        load_demand_observations(path)


def test_rejects_zero_quantity(tmp_path):
    path = tmp_path / "demand.csv"
    rows = valid_rows()
    rows[0]["quantity_demanded"] = "0"
    write_demand_csv(path, rows)

    with pytest.raises(ValueError, match="row 2"):
        load_demand_observations(path)
