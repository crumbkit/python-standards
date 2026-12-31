# Adoption map

A repository that adopts this standard keeps `python-standards.toml` at its
root. The map says which profiles the repository adopts, where it meets each
rule, which of its Python is maintained, and where it breaks a rule. The
repository names the map in its `standards.toml`, beside the index that
trew reads.

## Tables

| Table | Holds | Required |
| --- | --- | --- |
| `schema` | `"python-standards/adoption/v1"` | yes |
| `standards` | `version`, and the `commit` of this repository that the map was last reviewed against | yes |
| `profiles` | the adopted profiles, always including `"base"` | yes |
| `[[binding]]` | `rule`, `owners` (files), `checks`, `note`: where the repository meets a rule | for each rule of an adopted profile, because trew reports only the rules a map binds |
| `[[decision]]` | a choice that a rule leaves to the repository | see below |
| `[[exception]]` | `rule`, `paths`, `owner`, `reason`, `correction` | for each place that breaks a rule |

## Decisions

A decision has four fields, and none may be empty: `id`, `requirement`
(what the repository does), `reason` (why) and `realizations` (the files
that carry it out, each of which exists).

| Decision | Required when | `requirement` states |
| --- | --- | --- |
| `paths` | always | the folders and files whose Python is maintained, and each folder left out with the reason, such as "one-off scripts kept as evidence" |
| `schedule` | the repository has no CI (PY-6) | the command that runs the checks, how often it runs, and where a failure is recorded |

## Exceptions

- An exception covers one rule at the listed `paths` (files, or folders
  ending in `/`).
- `owner` names the role that removes the exception. `reason` says why the
  rule is broken. `correction` says what removes the exception.
- An exception whose paths no longer exist is deleted in the change that
  makes it stale.
- A finding suppressed at the code with its reason, as PY-3 and PY-5
  describe, needs no exception.

## Adopting

1. Copy [templates/pyproject.toml](templates/pyproject.toml) to the
   repository's root. In the copy, set `name` to the repository's name, set
   `[tool.ruff] extend-include` to the repository's Python scripts that
   have no `.py` suffix (or to `[]` when it has none), and set
   `[tool.mypy] files` to all of the repository's Python files and
   folders, including those scripts. Write the Python release the
   repository uses to `.python-version`, then run `uv lock` in the
   repository's root.
2. Copy [templates/ci.yml](templates/ci.yml) to
   `.github/workflows/python.yml`. A repository that already has a
   workflow may instead copy the template's `python` job into that
   workflow. If that workflow already has a `python` job, change the job to
   match the template's.
3. Write `python-standards.toml` at the repository's root. It is the
   adoption map that [Tables](#tables) and the sections after it describe,
   and the person adopting the standard writes it; step 4 writes only the
   index. Then name the map in `standards.toml` with this `[[adopt]]`
   entry:

   ```toml
   [[adopt]]
   file = "python-standards.toml"
   index = "standards/python-standards.toml"
   ```

   - A repository that already has a `standards.toml` adds the entry to
     it.
   - A repository whose first standard is python-standards has no
     `standards.toml` yet. It creates `standards.toml` at its root with
     these three settings, which
     [trew v0.9.0's docs/standards-toml.md](https://github.com/crumbkit/trew/blob/v0.9.0/docs/standards-toml.md)
     describes, followed by the `[[adopt]]` entry above, so the file
     holds the entry once. trew v0.9.0 reads it as `trew/standards/v3`,
     whose JSON Schema is
     [schemas/trew-standards-v3.schema.json](https://github.com/crumbkit/trew/blob/v0.9.0/schemas/trew-standards-v3.schema.json).
     It sets `repository` to its own name:

     ```toml
     schema = "trew/standards/v3"       # the format of standards.toml that trew v0.9.0 reads
     repository = "acme/widgets"        # the repository's name on the compliance page
     set = "crumbkit/standards"         # the standards set the compliance page compares against
     ```

     A repository whose CI calls an older trew release writes the schema
     that release's docs/standards-toml.md names instead, such as
     `trew/standards/v1` for trew v0.4.0.

4. Write the index with `scripts/write-index` from a checkout of
   crumbkit/trew at the release whose compliance workflow the repository's
   CI calls, because each release reads the index format its own
   `scripts/write-index` writes. Before you run the commands below,
   replace `<repository>` with the path of the adopting repository and
   each commit placeholder with the commit it names. The script takes two
   commits:

   - `python-standards=` takes the python-standards commit that the map's
     `standards.commit` names.
   - `standards=` takes a crumbkit/standards commit. A repository that
     already commits other indexes in `standards/`, such as that of
     rust-standards, uses the `groups_commit` those indexes name, so the
     report has one standards commit. This command prints the
     `groups_commit` lines; use the commit they name:

     ```sh
     grep '^groups_commit' <repository>/standards/*.toml
     ```

     A repository whose first standard is python-standards has no other
     index, so it uses the newest commit of crumbkit/standards' `main`.
     This command prints that commit before `refs/heads/main`:

     ```sh
     git ls-remote https://github.com/crumbkit/standards refs/heads/main
     ```

   Run these commands in the trew checkout. `mkdir -p` creates
   `standards/` when the repository has no such folder:

   ```sh
   mkdir -p <repository>/standards &&
     index=$(mktemp <repository>/standards/index.XXXXXX) &&
     scripts/write-index standards=<crumbkit/standards commit> \
       python-standards=<python-standards commit> >"$index" &&
     mv "$index" <repository>/standards/python-standards.toml
   ```

   The script writes to a new file in `standards/` first. `mktemp` gives
   that file a name no other run uses, so two runs at the same time never
   share it. `mv` replaces the index only if the script succeeds, so a
   failed run cannot replace the index with incomplete output. A failed
   run leaves the new file in `standards/`; delete it before you run the
   command again.

   For a repository whose CI calls trew v0.4.0, run the script at commit
   `cd60456f7be7be10003c1bc1c2ecb1e9f4304a57`, which writes
   `trew/index/v2`.
