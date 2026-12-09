# v0.1.3 — the tag tests run on the tag they check

v0.1.3 ships one fix to the release tooling. Two tests in
`tests/test_check_release_tag.py` cloned the project checkout and expected a
`main` branch in it. CI checks out a pushed tag with a detached HEAD, so those
tests failed when the tag push of v0.1.2 ran, and that run is red. The release
checks themselves passed on that run: the manifest of v0.1.2 was accepted and
its registry entry matched main. This release does not change the corpus, the
numbers or the review state.

Cite the tag and the manifest, not `main`:

```
poker-claims-lab v0.1.3 (commit and digests in manifest.json),
https://github.com/jejellyroll-fr/poker-claims-lab
```

## 1. Changed outcomes

None. `git diff v0.1.2..v0.1.3 -- claims` is empty: the same sixteen sheets,
with the same outcomes and the same per-sheet verdicts.

## 2. Corrected proofs and numbers

None. No proof, estimate or published number is corrected, and no number of
v0.1.2 is superseded. The manifest of this release was regenerated, as every
release regenerates its own; the digests of the sheets it lists are the ones
v0.1.1 and v0.1.2 recorded.

## 3. Superseded experiments

None. `results/` and `data/` are byte-identical to v0.1.2.

## 4. Review status

No change. No sheet moved between `unreviewed`, `in-review` and `reviewed`, and
no row of the [review ledger](../../docs/REVIEW_LEDGER.md) changed. A sheet
that was unreviewed in v0.1.2 is still unreviewed here.

## 5. Dependency and backend changes

* No new Python dependency. The change is in one test file and uses nothing
  but `git` and the standard library.
* Python 3.11 or newer is still required, for the reason v0.1.2 gives: the
  checker reads `pyproject.toml` with `tomllib`.
* CI is unchanged: the pushed-tag check still runs on Python 3.13 only, on
  main's copy of the script.
* Optional backends are untouched: the OpenSpiel cross-check lane did not
  change, and no pinned version moved.

## 6. Compatibility

* `manifest_version` stays 1. No field was added, removed or renamed, so a
  reader of a v0.1.2 manifest reads this one.
* The claim schema is unchanged, and the sheet front matter is parsed the way
  v0.1.2 parsed it.
* Older releases still verify. `python scripts/check_release_tag.py --all`
  accepts v0.1.0, v0.1.1 and v0.1.2.
* No file was removed or renamed, and no script changed its command line.

## What this release fixes

* **The tag tests in a tag checkout** (`c850ec1`). A clone copies branches, and
  a checkout detached at a tag has none. The tests now read main from
  `refs/heads/main` when it exists and from `refs/remotes/origin/main`
  otherwise, the ref the CI workflow fetches (`a345173`, `9ac22d9`).
* **The counted tags.** The test that runs the CI step on v0.1.1 asserted the
  string "checked 2 tags". It now counts the tags of the repository, so a new
  release does not break it.
* **The registry comparison.** The test that locks the committed registry to
  the bytes `--record` writes compared with the working tree, which on a tag
  checkout is the tagged tree and lacks that tag's own entry. It now reads
  main's committed copy, the file the pushed-tag check reads.

## What this release is not

* It is not a new version of the claims. The verdicts are those of v0.1.2.
* It does not make the v0.1.2 tag push green. That run tested the code the tag
  ships, which has the old tests, and a re-run does the same.
* The review state is unchanged: this release does not claim that any sheet was
  reviewed by someone else.
