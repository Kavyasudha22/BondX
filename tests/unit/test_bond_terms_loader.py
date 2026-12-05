
import pytest

from bondx.market_data.bond_terms_loader import load_bond_instruments


CSV_HEADER = (
    "instrument_id,face_value,annual_coupon_rate,"
    "issue_date,maturity_date,coupon_frequency_per_year,"
    "day_count_convention\n"
)


def write_csv(tmp_path, content):
    file_path = tmp_path / "bonds.csv"
    file_path.write_text(content, encoding="utf-8")
    return file_path


def valid_row():
    return (
        "BOND-001,1000,0.06,2025-01-01,"
        "2030-01-01,2,actual_365_fixed\n"
    )


def test_loads_valid_bond(tmp_path):
    path = write_csv(tmp_path, CSV_HEADER + valid_row())

    bonds = load_bond_instruments(path)

    assert len(bonds) == 1
    assert bonds[0].instrument_id == "BOND-001"
    assert str(bonds[0].terms.face_value) == "1000"
    assert str(bonds[0].terms.annual_coupon_rate) == "0.06"


def test_loads_multiple_bonds(tmp_path):
    second_row = (
        "BOND-002,2000,0.05,2024-01-01,"
        "2029-01-01,2,actual_365_fixed\n"
    )
    path = write_csv(
        tmp_path,
        CSV_HEADER + valid_row() + second_row,
    )

    bonds = load_bond_instruments(path)

    assert len(bonds) == 2


def test_returns_immutable_tuple(tmp_path):
    path = write_csv(tmp_path, CSV_HEADER + valid_row())

    bonds = load_bond_instruments(path)

    assert isinstance(bonds, tuple)


def test_rejects_duplicate_instrument_ids(tmp_path):
    path = write_csv(
        tmp_path,
        CSV_HEADER + valid_row() + valid_row(),
    )

    with pytest.raises(ValueError, match="Duplicate instrument_id"):
        load_bond_instruments(path)


def test_rejects_invalid_coupon_frequency(tmp_path):
    row = (
        "BOND-001,1000,0.06,2025-01-01,"
        "2030-01-01,5,actual_365_fixed\n"
    )
    path = write_csv(tmp_path, CSV_HEADER + row)

    with pytest.raises(ValueError, match="coupon_frequency"):
        load_bond_instruments(path)


def test_rejects_invalid_day_count_convention(tmp_path):
    row = (
        "BOND-001,1000,0.06,2025-01-01,"
        "2030-01-01,2,invalid_convention\n"
    )
    path = write_csv(tmp_path, CSV_HEADER + row)

    with pytest.raises(ValueError, match="Invalid bond data"):
        load_bond_instruments(path)


def test_rejects_maturity_before_issue_date(tmp_path):
    row = (
        "BOND-001,1000,0.06,2030-01-01,"
        "2025-01-01,2,actual_365_fixed\n"
    )
    path = write_csv(tmp_path, CSV_HEADER + row)

    with pytest.raises(ValueError, match="Invalid bond data"):
        load_bond_instruments(path)


def test_rejects_empty_csv(tmp_path):
    path = write_csv(tmp_path, CSV_HEADER)

    with pytest.raises(ValueError, match="no bond records"):
        load_bond_instruments(path)


def test_rejects_missing_columns(tmp_path):
    path = write_csv(
        tmp_path,
        "instrument_id,face_value\nBOND-001,1000\n",
    )

    with pytest.raises(ValueError, match="CSV columns"):
        load_bond_instruments(path)


def test_rejects_missing_file(tmp_path):
    path = tmp_path / "missing.csv"

    with pytest.raises(OSError, match="Cannot read bond data file"):
        load_bond_instruments(path)
