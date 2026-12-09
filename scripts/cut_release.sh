#!/bin/sh
# Cut a release tag end to end: section 3 of docs/RELEASES.md as one command.
#
# The tag is created on the release commit (the one with the notes), the
# manifest is written for it, the manifest is committed, the tag is moved to
# that commit, the entry is recorded with --record, the entry is committed, and
# the tag and main are pushed together. The claim checks, the tag checks and
# the full test suite run before the tag exists, so a tree that fails is not
# tagged. Nothing leaves the clone before the push, so a failure leaves the tag
# and both commits local.
#
# Usage: sh scripts/cut_release.sh [--dry-run] <tag> [<remote>]
#
# --dry-run runs the preflight, then prints every step of the cut in the order
# the real cut takes them, and changes nothing: no check runs, no tag, commit
# or push is made, and only the preflight reads the remote.
#
# PYTHON names the interpreter: the project's .venv/bin/python when there is
# one, else python3 from PATH.
set -eu

usage="usage: cut_release.sh [--dry-run] <tag> [<remote>]"
dry_run=0
if [ "${1:-}" = --dry-run ]; then
    dry_run=1
    shift
fi
tag=${1:?$usage}
remote=${2:-origin}
if [ -n "${PYTHON:-}" ]; then
    python=$PYTHON
elif [ -x .venv/bin/python ]; then
    python=.venv/bin/python
else
    python=python3
fi
steps=0

fail() {
    echo "error: $*" >&2
    exit 1
}

# A command as a reader would type it: an argument with a space is quoted.
as_typed() {
    typed=
    for arg in "$@"; do
        case $arg in
            *" "*) arg="'$arg'" ;;
        esac
        typed="$typed $arg"
    done
    printf '%s' "${typed# }"
}

# Every step of the cut goes through run, so --dry-run prints the commands the
# real cut executes, in the same order, rather than a second list that can fall
# out of date. In a dry run a step prints and does nothing else.
run() {
    if [ "$dry_run" = 1 ]; then
        steps=$((steps + 1))
        printf '%2d. %s\n' "$steps" "$(as_typed "$@")"
        return 0
    fi
    "$@"
}

# The phase labels of the real cut; a dry run leaves them out, since nothing runs.
announce() {
    [ "$dry_run" = 1 ] || printf 'running %s\n' "$1"
}

cd "$(git rev-parse --show-toplevel)"
branch=$(git rev-parse --abbrev-ref HEAD)
[ "$branch" = main ] || fail "on branch $branch, not main: cut a release from main"
[ -z "$(git status --porcelain)" ] ||
    fail "the working tree is not clean, and the manifest describes a commit"
[ -f "releases/$tag/RELEASE_NOTES.md" ] ||
    fail "releases/$tag/RELEASE_NOTES.md is missing: write the notes of section 5 first"
if git rev-parse --verify --quiet "refs/tags/$tag" >/dev/null; then
    fail "tag $tag already exists here"
fi
if git ls-remote --exit-code --tags "$remote" "refs/tags/$tag" >/dev/null 2>&1; then
    fail "$remote already has tag $tag"
fi

if [ "$dry_run" = 1 ]; then
    echo "dry run: $tag from $branch, pushed to $remote. Nothing runs and nothing changes."
fi

# steps begin
# A release that does not pass here cannot be cut: no tag exists yet, so a
# failure leaves the clone exactly as it was.
announce "the claim checks"
run "$python" -m poker_claims_lab check
announce "the tag checks"
run "$python" scripts/check_release_tag.py --all
announce "the test suite"
run "$python" -m pytest

# The manifest names the tag, so the tag exists before it is written.
run git tag "$tag"
run "$python" scripts/release_manifest.py --ref "$tag" --out "releases/$tag/manifest.json"
run git add "releases/$tag/manifest.json"
run git commit -q -m "Add the $tag manifest"
# The tagged commit adds only the manifest, so the manifest describes its
# parent, which is the content the digests hash.
run git tag -f "$tag"
run "$python" scripts/check_release_tag.py --record "$tag"
run git add releases/registry.json
run git commit -q -m "Record $tag"
run git push "$remote" "refs/tags/$tag" "refs/heads/$branch"
# steps end

# A dry run changed nothing, so there is no release to report.
[ "$dry_run" = 1 ] || echo "cut $tag: tag and $branch pushed to $remote"
