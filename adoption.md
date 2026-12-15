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
   repository's root, name its scripts and files, write `.python-version`,
   and run `uv lock`.
2. Copy the `python` job of [templates/ci.yml](templates/ci.yml) into the
   repository's CI.
3. Write `python-standards.toml` and add it to `standards.toml`:

   ```toml
   [[adopt]]
   file = "python-standards.toml"
   index = "standards/python-standards.toml"
   ```

4. Write the index with `scripts/write-index` from a checkout of
   crumbkit/trew at the release whose compliance workflow the repository's
   CI calls, because each release reads the index format its own
   `scripts/write-index` writes. The script takes two commits:

   - `python-standards=` takes the python-standards commit that the map's
     `standards.commit` names.
   - `standards=` takes a crumbkit/standards commit. A repository that
     already commits other indexes in `standards/`, such as that of
     rust-standards, uses the `groups_commit` those indexes name, so the
     report has one standards commit. This command prints it:

     ```sh
     grep '^groups_commit' <repository>/standards/*.toml
     ```

     A repository whose first standard is python-standards has no other
     index, so it uses the newest commit of crumbkit/standards' `main`.
     This command prints that commit before `refs/heads/main`:

     ```sh
     git ls-remote https://github.com/crumbkit/standards refs/heads/main
     ```

   Run these commands in the trew checkout. `<repository>` is the path of
   the adopting repository. `mkdir -p` creates `standards/` when the
   repository has no such folder:

   ```sh
   mkdir -p <repository>/standards &&
     scripts/write-index standards=<crumbkit/standards commit> \
       python-standards=<python-standards commit> >/tmp/index.toml &&
     mv /tmp/index.toml <repository>/standards/python-standards.toml
   ```

   For a repository whose CI calls trew v0.4.0, run the script at commit
   `cd60456f7be7be10003c1bc1c2ecb1e9f4304a57`, which writes
   `trew/index/v2`.
