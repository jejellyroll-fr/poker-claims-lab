#!/bin/sh
# Check that a tag pushed to origin is recorded on main the way --record writes
# it. CI runs this from .github/workflows/release-registry.yml and the tests run
# the same file, so the check has one copy.
#
# Usage: sh scripts/check_pushed_tag.sh <tag> [<main ref>]
#
# PYTHON names the interpreter: the project's .venv/bin/python when there is
# one, else python3 from PATH.
set -eu

tag=${1:?usage: check_pushed_tag.sh <tag> [<main ref>]}
main=${2:-refs/remotes/origin/main}
if [ -n "${PYTHON:-}" ]; then
    python=$PYTHON
elif [ -x .venv/bin/python ]; then
    python=.venv/bin/python
else
    python=python3
fi

if ! git rev-parse --verify --quiet "$main" >/dev/null; then
    echo "error: no $main: fetch main before checking a pushed tag" >&2
    exit 1
fi

# The entry is committed on main after the tag is cut, so main's copy is the
# one to compare against: the tagged tree does not hold it.
if ! git checkout --quiet "$main" -- releases/registry.json; then
    echo "error: $main ships no releases/registry.json: no tag is recorded there" >&2
    exit 1
fi

"$python" scripts/check_release_tag.py --record "$tag"

if ! git diff --exit-code -- releases/registry.json; then
    echo "error: $main does not hold the entry --record writes for $tag" >&2
    exit 1
fi

# --all reads the registry from main, not from the re-recorded working tree.
"$python" scripts/check_release_tag.py --all
