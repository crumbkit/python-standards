# python-standards

These are the rules that crumbkit's maintained Python follows: the scripts,
tools and tests that people keep working, whatever language the rest of the
repository is in. Each rule says what to do, gives a reason when the reason
is not obvious, and names the check that enforces it.

The rules are a draft. Nothing here is versioned or tagged yet.

[rust-standards](https://github.com/crumbkit/rust-standards),
[typescript-standards](https://github.com/crumbkit/typescript-standards) and
[swift-standards](https://github.com/crumbkit/swift-standards) are the
companion sets for other languages. A repository adopts this standard
beside its language's standard when it holds Python that people maintain.

## Index

```text
README.md                  what the standard is, this index and how it is checked
DOCS.md                    the index of the docs, which AGENTS.md links
AGENTS.md                  rules for editing this repository
adoption.md                the python-standards.toml format, and how to write the index trew reads
profiles/
├── base.md                PY-*  every project
└── pins.toml              where a project pins its Python release (PY-1), which trew reads
templates/
├── pyproject.toml         the settings PY-2 to PY-5 need, which a project copies once
└── ci.yml                 the pull-request job that runs PY-2 to PY-6 on the release PY-1 pins
tests/
├── fixture/               a project that meets every rule
├── test_template.py       runs templates/ci.yml's steps on the fixture, and on copies that break a rule
├── test_ci_python.py      checks that each CI job that runs Python installs the release .python-version names
├── test_python_files.py   checks that mypy names the folders holding this repository's Python
├── pins.sh                checks profiles/pins.toml with rust-standards' bin/pins
└── pins.expected          the pins this repository's pins.toml names
.github/workflows/ci.yml   this repository's CI
.github/dependabot.yml     the weekly pull requests that move this repository's pins
```

## How the rules are checked

- Each rule in [profiles/base.md](profiles/base.md) names one concern group
  from the shared list in
  [crumbkit/standards](https://github.com/crumbkit/standards). CI runs that
  repository's `bin/rule-groups` at a pinned commit and fails when a rule
  names no group or a group the list lacks.
- [profiles/pins.toml](profiles/pins.toml) says where a project pins its
  Python release. trew copies it into each index and judges the pin against
  the project's files. CI checks the file with rust-standards' `bin/pins`
  at a pinned commit, so this repository keeps no copy of that script. The
  `pins` job runs it on the Python release `.python-version` names.
- CI runs [templates/ci.yml](templates/ci.yml)'s job on this repository,
  and `tests/test_template.py` runs the job's steps on
  [tests/fixture](tests/fixture).

## Licence

These standards are available under either the [MIT licence](LICENSE-MIT)
or the [Apache License, Version 2.0](LICENSE-APACHE), at your option.
