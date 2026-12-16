import subprocess
import sys
from pathlib import Path

from greet import greeting

SCRIPT = Path(__file__).resolve().parent.parent / "bin" / "greet"


def test_greeting_names_the_person() -> None:
    assert greeting("Ada") == "Hello, Ada."


def test_the_script_greets_each_name() -> None:
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "Ada", "Grace"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout == "Hello, Ada.\nHello, Grace.\n"
