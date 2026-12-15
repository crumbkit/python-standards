# base

Every project that adopts python-standards follows these rules. A project's
Python is every file the project runs or imports with Python, including
scripts with no `.py` suffix. Files the adoption map lists as not
maintained, such as one-off experiment scripts, are outside the rules.

## tool

| ID | Group | Rule | Check |
| --- | --- | --- | --- |
| PY-1 | `language-version` | The project pins one Python release in `.python-version`, whose first line is the release as `x.y.z`. CI installs that release, and local runs use it through uv, which reads the same file. | pin in `profiles/pins.toml`, judged by trew |
| PY-2 | `dependencies` | The checking tools (ruff, mypy and pytest) and every third-party package the project's Python imports are pinned to exact versions in `pyproject.toml` and locked in a committed `uv.lock`. A script that declares its own dependencies inline locks them with `uv lock --script`, which writes `<script>.lock` beside it. Checks run with `uv run --frozen`, so a run never resolves versions anew. | `uv lock --check`; the CI job runs `uv run --frozen` |
| PY-3 | `build` | `ruff check` passes with ruff's default rules. A suppression is `# noqa: <code>` followed by the reason. The ruff configuration names each Python script that has no `.py` suffix in `extend-include`, because ruff skips such a file when it walks a folder and still reports that all checks passed. | `uv run --frozen ruff check` |
| PY-4 | `build` | `ruff format --check` passes with ruff's default settings. | `uv run --frozen ruff format --check` |
| PY-5 | `types` | mypy passes on the project's Python with `check_untyped_defs = true`, so the bodies of functions without annotations are checked too. A suppression is `# type: ignore[<code>]` followed by the reason. | `uv run --frozen mypy` |
| PY-6 | `testing` | The project's tests pass on every pull request, or, in a repository with no CI, on the schedule its adoption map names. Tests written in Python run under pytest, which also runs `unittest` tests. A script may instead be tested as a command by a shell harness that CI runs. | the CI job, or the scheduled check the map names |

## Reasons

- PY-1: without a pin, CI runs whatever `python3` the runner image ships
  (3.12 on ubuntu-24.04), while a developer's machine may run a newer
  release, so a script can pass in one place and fail in the other.
- PY-2: ruff's findings depend on its version. ruff 0.17's default rule set
  is much wider than older releases', so an unpinned ruff changes what
  passes without any change to the code.
- PY-3: the extensionless-script clause exists because `ruff check .` over
  a folder that holds only an extensionless script reports "All checks
  passed" without reading the script.
- PY-5: mypy's default settings skip the body of a function that has no
  annotations, and most small scripts have none, so the default run checks
  almost nothing. Full `--strict` is left out until a project needs it.
