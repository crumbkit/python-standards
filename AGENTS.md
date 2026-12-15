# Working on python-standards

[README.md](README.md) indexes the repository.

- A rule is one table row: its ID, its concern group, its statement and its
  check.
- A rule names the cheapest check that can enforce it.
- A rule gives a reason only when the reason is not obvious. Long reasons go
  in the profile's Reasons section.
- A new rule names, in its pull request, the failure it prevents in a
  project that adopts it, measured in a real project.
- Rule IDs are never renumbered. A withdrawn rule stays in its table, marked
  withdrawn.
- Rules describe general patterns. They never describe the internals of a
  project that adopts them.
- A change to `templates/ci.yml` makes the same change to the `python` job
  of `.github/workflows/ci.yml`; `tests/test_template.py` fails otherwise.
- Run `uv run --frozen pytest` and `sh tests/pins.sh <bin/pins>` before a
  push.
- Write plain declarative sentences with a named subject.
- Commit messages and pull request bodies describe the rules that changed
  and carry no attribution lines.
