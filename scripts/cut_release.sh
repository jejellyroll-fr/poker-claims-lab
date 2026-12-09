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
# Usage: sh scripts/cut_release.sh <tag> [<remote>]
#
# PYTHON names the interpreter: the project's .venv/bin/python when there is
# one, else python3 from PATH.
set -eu

tag=${1:?usage: cut_release.sh <tag> [<remote>]}
remote=${2:-origin}
if [ -n "${PYTHON:-}" ]; then
    python=$PYTHON
elif [ -x .venv/bin/python ]; then
    python=.venv/bin/python
else
    python=python3
fi

fail() {
    echo "error: $*" >&2
    exit 1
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

# A release that does not pass here cannot be cut: no tag exists yet, so a
# failure leaves the clone exactly as it was.
echo "running the claim checks"
"$python" -m poker_claims_lab check
echo "running the tag checks"
"$python" scripts/check_release_tag.py --all
echo "running the test suite"
"$python" -m pytest

# The manifest names the tag, so the tag exists before it is written.
git tag "$tag"
"$python" scripts/release_manifest.py --ref "$tag" --out "releases/$tag/manifest.json"
git add "releases/$tag/manifest.json"
git commit -q -m "Add the $tag manifest"
# The tagged commit adds only the manifest, so the manifest describes its
# parent, which is the content the digests hash.
git tag -f "$tag" >/dev/null
"$python" scripts/check_release_tag.py --record "$tag"
git add releases/registry.json
git commit -q -m "Record $tag"
git push "$remote" "refs/tags/$tag" "refs/heads/$branch"
echo "cut $tag: tag and $branch pushed to $remote"
