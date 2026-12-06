
import os
import subprocess
import sys
import venv
from pathlib import Path


ROOT = Path(__file__).resolve().parent
VENV_DIR = ROOT / ".venv"

if os.name == "nt":
    PYTHON = VENV_DIR / "Scripts" / "python.exe"
else:
    PYTHON = VENV_DIR / "bin" / "python"

LOCK_FILE = ROOT / "requirements-dev.lock"


def run_command(command: list[str]) -> None:
    print(f"\nRunning: {' '.join(command)}", flush=True)
    subprocess.run(command, cwd=ROOT, check=True)


def main() -> int:
    if sys.version_info < (3, 11):
        print("BondX requires Python 3.11 or later.")
        return 1

    if not LOCK_FILE.exists():
        print(f"Dependency lockfile not found: {LOCK_FILE}")
        return 1

    try:
        # Create the virtual environment if necessary.
        if not PYTHON.exists():
            print("Creating BondX virtual environment...", flush=True)
            venv.EnvBuilder(with_pip=True).create(VENV_DIR)

        # Install pinned development dependencies.
        run_command([
            str(PYTHON),
            "-m",
            "pip",
            "install",
            "--require-hashes",
            "-r",
            str(LOCK_FILE),
        ])

        # Install BondX without resolving unpinned dependencies.
        run_command([
            str(PYTHON),
            "-m",
            "pip",
            "install",
            "--no-deps",
            "--no-build-isolation",
            "-e",
            str(ROOT),
        ])

        # Execute the existing sample evaluation workflow.
        run_command([
            str(PYTHON),
            "-m",
            "bondx",
        ])

        print("\nBondX completed successfully.", flush=True)
        return 0

    except subprocess.CalledProcessError as exc:
        print(f"\nBondX execution failed with exit code {exc.returncode}.")
        return exc.returncode or 1
    except (OSError, RuntimeError) as exc:
        print(f"\nBondX setup failed: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
