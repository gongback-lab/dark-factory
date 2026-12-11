import subprocess
import sys
from pathlib import Path

APP = Path(__file__).resolve().parents[1] / "app.py"


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(APP), *args], capture_output=True, text=True)


def test_addition() -> None:
    assert run("2", "+", "3").stdout.strip() == "5"


def test_subtraction() -> None:
    assert run("7", "-", "4").stdout.strip() == "3"


def test_bad_usage_exits_nonzero() -> None:
    assert run("2").returncode != 0
