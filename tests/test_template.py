"""templates/ci.yml checks a project that meets profiles/base.md, and fails one
that breaks a rule.

Each test copies tests/fixture to a temporary folder and runs the template's
`run` steps there, in order, with the uv and Python of the job that runs the
tests. The repository's own CI runs the template's job on this repository, so
the actions the template names run too.
"""

import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "templates" / "ci.yml"
FIXTURE = ROOT / "tests" / "fixture"
STEPS = ["lock", "lint", "format", "types", "tests"]


def job(path: Path) -> dict[str, Any]:
    workflow = yaml.safe_load(path.read_text())
    python: dict[str, Any] = workflow["jobs"]["python"]
    return python


def commands() -> dict[str, str]:
    return {
        step["name"]: step["run"] for step in job(TEMPLATE)["steps"] if "run" in step
    }


@pytest.fixture
def project(tmp_path: Path) -> Path:
    copy = tmp_path / "project"
    shutil.copytree(
        FIXTURE,
        copy,
        ignore=shutil.ignore_patterns(".venv", "*_cache", "__pycache__"),
    )
    return copy


def run(step: str, project: Path) -> subprocess.CompletedProcess[str]:
    # The outer `uv run` names its own environment; the fixture uses its own.
    env = {key: value for key, value in os.environ.items() if key != "VIRTUAL_ENV"}
    return subprocess.run(
        ["sh", "-c", commands()[step]],
        cwd=project,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def test_the_template_runs_each_check_in_order() -> None:
    assert list(commands()) == STEPS
    uses = [
        step["uses"].split("@")[0] for step in job(TEMPLATE)["steps"] if "uses" in step
    ]
    assert uses == ["actions/checkout", "actions/setup-python", "astral-sh/setup-uv"]
    setup_python = next(
        step
        for step in job(TEMPLATE)["steps"]
        if "setup-python" in step.get("uses", "")
    )
    assert setup_python["with"] == {"python-version-file": ".python-version"}


def test_this_repository_runs_the_template_job_unchanged() -> None:
    assert job(ROOT / ".github" / "workflows" / "ci.yml") == job(TEMPLATE)


def test_the_fixture_passes_every_step(project: Path) -> None:
    for step in STEPS:
        result = run(step, project)
        assert result.returncode == 0, f"{step}:\n{result.stdout}{result.stderr}"


def test_a_lock_that_does_not_match_pyproject_fails_the_lock_step(
    project: Path,
) -> None:
    pyproject = project / "pyproject.toml"
    pyproject.write_text(
        pyproject.read_text().replace('"pytest==9.2.0"', '"pytest==9.1.0"')
    )
    assert run("lock", project).returncode != 0


def test_a_finding_in_a_script_without_a_suffix_fails_the_lint_step(
    project: Path,
) -> None:
    script = project / "bin" / "greet"
    script.write_text(
        script.read_text().replace("import sys\n", "import os\nimport sys\n")
    )
    result = run("lint", project)
    assert result.returncode != 0
    assert "bin/greet" in result.stdout


def test_an_unformatted_file_fails_the_format_step(project: Path) -> None:
    module = project / "greet.py"
    module.write_text(module.read_text().replace("(name: str)", "( name:str )"))
    result = run("format", project)
    assert result.returncode != 0
    assert "greet.py" in result.stdout


def test_a_type_error_in_an_unannotated_function_fails_the_types_step(
    project: Path,
) -> None:
    module = project / "greet.py"
    module.write_text(module.read_text() + "\n\ndef shout():\n    return 1 + 'a'\n")
    result = run("types", project)
    assert result.returncode != 0
    assert "greet.py" in result.stdout


def test_a_failing_test_fails_the_tests_step(project: Path) -> None:
    module = project / "greet.py"
    module.write_text(module.read_text().replace("Hello", "Goodbye"))
    assert run("tests", project).returncode != 0
