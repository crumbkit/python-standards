"""pyproject.toml's mypy settings name every folder that holds the
repository's Python (PY-5).

A bare `mypy` checks only the files and folders [tool.mypy] files names, so
a .py file outside them goes unchecked while mypy still reports success.
tests/fixture is a project of its own, which tests/test_template.py checks
with the fixture's settings, so the repository's mypy leaves it out.
"""

import re
import subprocess
import tomllib
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = "tests/fixture/"


def tracked() -> list[str]:
    result = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=ROOT,
        capture_output=True,
        check=True,
    )
    return [name for name in result.stdout.decode().split("\0") if name]


def mypy_settings() -> dict[str, Any]:
    settings: dict[str, Any] = tomllib.loads((ROOT / "pyproject.toml").read_text())
    mypy: dict[str, Any] = settings["tool"]["mypy"]
    return mypy


def outside_named_folders(files: list[str], named: list[str]) -> list[str]:
    """Returns the .py files that no folder in `named` holds. A .py file
    named on its own does not count, because a new file beside it would
    then go unchecked."""
    folders = [Path(entry) for entry in named]
    return sorted(
        name
        for name in files
        if name.endswith(".py")
        and not any(folder in Path(name).parents for folder in folders)
    )


def test_a_py_file_named_on_its_own_is_found() -> None:
    files = ["tests/test_a.py", "tests/deep/test_b.py", "lib/c.py", "bin/tool"]
    assert outside_named_folders(files, ["bin/tool", "tests", "lib/c.py"]) == [
        "lib/c.py"
    ]


def test_mypy_names_the_folders_that_hold_python() -> None:
    files = [name for name in tracked() if not name.startswith(FIXTURE)]
    missing = outside_named_folders(files, mypy_settings()["files"])
    assert missing == [], "name the folders holding these in [tool.mypy] files"


def test_mypy_leaves_the_fixture_to_its_own_settings() -> None:
    exclude = re.compile(mypy_settings().get("exclude", "(?!)"))
    fixture = [name for name in tracked() if name.startswith(FIXTURE)]
    assert fixture
    assert [name for name in fixture if not exclude.search(name)] == []
