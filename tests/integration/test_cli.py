
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def run_bondx(*arguments):
    return subprocess.run(
        [sys.executable, "-m", "bondx", *arguments],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
    )


def test_default_cli_values_all_bonds():
    result = run_bondx()

    assert result.returncode == 0
    assert "Market quotes loaded: 5" in result.stdout
    assert "Demand observations loaded: 5" in result.stdout
    assert "Price elasticity:" in result.stdout

    for instrument_id in [
        "BOND-001",
        "BOND-002",
        "BOND-003",
        "BOND-004",
        "BOND-005",
    ]:
        assert f"Instrument: {instrument_id}" in result.stdout

    assert "Bonds successfully valued: 5" in result.stdout


def test_cli_values_one_selected_bond():
    result = run_bondx("--instrument-id", "BOND-001")

    assert result.returncode == 0
    assert "Instrument: BOND-001" in result.stdout
    assert "Bonds successfully valued: 1" in result.stdout
    assert "Instrument: BOND-002" not in result.stdout


def test_cli_rejects_unknown_instrument():
    result = run_bondx("--instrument-id", "BOND-999")

    assert result.returncode != 0
    assert "No bond terms found for BOND-999" in result.stderr


def test_cli_accepts_custom_bond_data_path():
    bond_file = PROJECT_ROOT / "data" / "bonds" / "sample_bonds.csv"

    result = run_bondx(
        "--bonds",
        str(bond_file),
        "--instrument-id",
        "BOND-001",
    )

    assert result.returncode == 0
    assert "Instrument: BOND-001" in result.stdout
