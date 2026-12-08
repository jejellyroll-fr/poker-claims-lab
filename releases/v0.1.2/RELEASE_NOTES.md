# v0.1.2 — a release you can check after the fact

v0.1.2 adds the machinery that lets a release be checked once it exists. A tag
is now verified against its manifest and its release notes, recorded in
`releases/registry.json` at the commit it names, refused by a hook before the
push leaves the clone, checked again by CI after the tag arrives, and cut by one
command. No claim sheet, evidence file, benchmark or recorded number changed:
the corpus released here is the one of [v0.1.1](../v0.1.1/RELEASE_NOTES.md).

Cite the tag and the manifest, not `main`:

```
poker-claims-lab v0.1.2 (commit and digests in manifest.json),
https://github.com/jejellyroll-fr/poker-claims-lab
```

## 1. Changed outcomes

None. The corpus is the same sixteen sheets as v0.1.0 and v0.1.1, with the same
outcomes and the same per-sheet verdicts. `git diff v0.1.1..v0.1.2 -- claims` is
empty, so no sheet was added, removed or re-verdicted.

## 2. Corrected proofs and numbers

None. No proof, estimate or published number was corrected, and no number of an
earlier release is superseded. The manifest of this release was regenerated, as
every release regenerates its own; the digests of the sheets it lists are the
ones v0.1.1 recorded.

## 3. Superseded experiments

None. `results/` and `data/` are byte-identical to v0.1.1, and no experiment
was replaced by a better model or a larger sample.

## 4. Review status

No change. No sheet moved between `unreviewed`, `in-review` and `reviewed`, and
no row of the [review ledger](../../docs/REVIEW_LEDGER.md) changed. This
release makes no new review claim: a sheet that was unreviewed in v0.1.1 is
still unreviewed here.

## 5. Dependency and backend changes

* No new Python dependency. `scripts/check_release_tag.py`,
  `scripts/release_manifest.py` and the release scripts use the standard
  library only (`029fe32`).
* Python 3.11 or newer is still required, because the checker reads
  `pyproject.toml` with `tomllib`; the hook states the reason when the
  interpreter is older (`545140d`).
* Two POSIX `sh` scripts are new: `scripts/check_pushed_tag.sh` (`2cf11c2`) and
  `scripts/cut_release.sh` (`5308452`).
* CI runs the pushed-tag check on Python 3.13 only, and on `main`'s copy of the
  script rather than the tagged tree (`a345173`, `9ac22d9`).
* Optional backends are untouched: the OpenSpiel cross-check lane did not
  change, and no pinned version moved.

## 6. Compatibility

* `manifest_version` stays 1. No field was added, removed or renamed, so a
  reader of a v0.1.1 manifest reads this one.
* The claim schema is unchanged, and the sheet front matter is parsed the way
  v0.1.1 parsed it.
* Older releases still verify. `python scripts/check_release_tag.py --all`
  accepts v0.1.1 and keeps the historical exception for v0.1.0, which ships no
  manifest (`c7b4aec`, `d3f6f5e`).
* The new artifacts are additive: `releases/registry.json` (`d3f6f5e`) and the
  criteria added to section 2 of [docs/RELEASES.md](../../docs/RELEASES.md)
  (`cf7e979`, `dd35caf`).

## What this release adds

* **A tag checker.** `scripts/check_release_tag.py` verifies one tag
  (`029fe32`), refuses anything that is not a tag ref (`70c642f`), checks the
  tag policy against `pyproject.toml` (`69caaf3`), rejects a manifest that
  omits part of the tagged tree (`d4fb120`), and requires
  `releases/<tag>/RELEASE_NOTES.md` with the six sections of section 5
  (`cf7e979`). `--all` covers every tag and keeps v0.1.0 as the one listed
  exception (`c7b4aec`, `52f6a2c`).
* **A registry.** `releases/registry.json` records, for each published tag, the
  commit it points at and the SHA-256 of its manifest, and `--all` rejects a tag
  that moved, lost its manifest or was never recorded (`d3f6f5e`).
* **A recorder.** `--record <tag>` writes or updates that entry from the tag
  itself (`7ca0610`), and refuses a tag that `--all` would reject (`fee0150`).
  The committed file is locked to the bytes `--record` writes (`03e67a3`).
* **A pre-push hook.** `hooks/pre-push` runs the checker when a push carries a
  tag to `origin` (`39acae4`), leaves other remotes and tag deletions alone
  (`fd9e77b`), and stops when the interpreter cannot read `tomllib`
  (`545140d`).
* **CI backstops.** CI fails on a tag that ships no manifest (`db4e38f`), and a
  step re-records the pushed tag on top of `main` and fails when the entry
  differs (`7558215`). The step runs main's copy of the script, so a tag cut
  before it existed is still checked (`9ac22d9`, `87cd8b1`).
* **One command.** `scripts/cut_release.sh` performs the five steps of section 3
  and refuses to start on a dirty tree, off `main`, without notes, or with the
  tag already present locally or on the remote (`5308452`).

## What this release is not

* It is not a new version of the claims. The verdicts are those of v0.1.1.
* The hook it ships runs in the maintainer's clone. A clone that never enabled
  it is caught by CI afterwards, not before the push.
* The review state is unchanged: this release does not claim that any sheet was
  reviewed by someone else.
