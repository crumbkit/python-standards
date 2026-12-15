#!/bin/sh
# check calls each test function by name, which shellcheck cannot follow.
# shellcheck disable=SC2329
# Checks profiles/pins.toml with rust-standards' bin/pins, whose path is the
# first argument, and judges the PY-1 pin against tests/fixture and against
# projects that break it. Each test prints "ok" or "FAIL" with its name, and
# the script exits 1 when any test fails.
set -u
[ $# -eq 1 ] || {
  echo "usage: tests/pins.sh <rust-standards' bin/pins>" >&2
  exit 2
}
script=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
cd "$(dirname "$0")/.." || exit 2
out=$(mktemp)
err=$(mktemp)
made=$(mktemp -d)
trap 'rm -rf "$out" "$err" "$made"' EXIT
failed=0
status=0

# run [--project <dir>] <standard-dir> runs the script and keeps its exit
# status in $status, its stdout in $out and its stderr in $err.
run() {
  python3 -I "$script" "$@" >"$out" 2>"$err"
  status=$?
}

exits() { [ "$status" -eq "$1" ]; }
prints() { [ "$(cat "$out")" = "$1" ]; }

# check <name> <test function> runs the function and reports the test.
check() {
  if "$2"; then
    echo "ok   $1"
  else
    echo "FAIL $1"
    echo "  exit $status; stdout:"
    sed 's/^/    /' "$out"
    echo "  stderr:"
    sed 's/^/    /' "$err"
    failed=1
  fi
}

own_pins_hold() {
  run .
  exits 0 && prints "$(cat tests/pins.expected)" && [ ! -s "$err" ]
}
check "this repository's pins.toml holds and names the pins tests/pins.expected lists" \
  own_pins_hold

fixture_passes() {
  run --project tests/fixture .
  exits 0 && prints "PY-1 .python-version pass"
}
check "tests/fixture's .python-version meets PY-1" fixture_passes

mkdir -p "$made/minor" "$made/missing"
printf '3.15\n' >"$made/minor/.python-version"

minor_fails() {
  run --project "$made/minor" .
  exits 1 && prints "PY-1 .python-version fail"
}
check "a .python-version that names only x.y fails PY-1" minor_fails

missing_fails() {
  run --project "$made/missing" .
  exits 1 && prints "PY-1 .python-version fail"
}
check "a project with no .python-version fails PY-1" missing_fails

exit "$failed"
