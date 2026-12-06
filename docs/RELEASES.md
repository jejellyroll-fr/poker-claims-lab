# Releases and archiving

A citation that points at `main` is not reproducible: the branch moves, and a
verdict quoted in a paper may describe a sheet that has since changed. A
**research release** is an immutable, described state of this repository: a
tag, a commit, a manifest and release notes. This page defines what may be
released, what the archive contains, and what a release does **not** claim.

## 1. What a release is

A release is a git tag of the form `vMAJOR.MINOR.PATCH` pointing at a commit
whose `scripts/release_manifest.py --ref <tag>` output is committed next to
the release notes. Reproducing a release means: cloning the repository,
checking out the commit, installing the declared environment, and running the
commands in the manifest's `reconstruction` block.

Machine-readable citation metadata lives in [`CITATION.cff`](../CITATION.cff).
Cite a release, not the branch. When a release has a DOI (section 7), cite the
DOI **and** the commit; the DOI alone does not identify a revision of a sheet.

## 2. Release criteria

A tag may be created only when all of the following hold. Criteria are
cumulative; a release never waives one because it is small.

| criterion | how it is checked |
| :-- | :-- |
| Every claim sheet is valid under the metadata schema | `poker_claims_lab check` |
| Every generated header and French index is up to date | `check` (fails on stale files) |
| English and French sheets agree structurally and are current | `check` + `tests/test_translations.py` |
| Every sheet has a row in the [review ledger](REVIEW_LEDGER.md) | `check` |
| The full test suite passes on the supported Python versions | CI |
| Every published number comes from a listed evidence path | `tests/test_sheet_maths.py`, issue #24 checks |
| The manifest is generated for the tagged commit and committed | `scripts/release_manifest.py --ref <tag>` |
| Release notes list every outcome that changed since the last tag | section 5 |
| No identifying material and no personal data are included | [editorial policy](EDITORIAL_POLICY.md) |

The commands above are shown as an install provides them.
`python -m poker_claims_lab check` runs the same code when the environment's
scripts directory is not on `PATH`, for example in a job that has not activated
the virtual environment.

A release may contain `unreviewed` sheets. It must not describe them as
reviewed, and the release notes must say what the review state is.

## 3. The archive manifest

`scripts/release_manifest.py` writes JSON (standard library only, no network).
It describes the tagged commit, so a released state can be reconstructed from
the manifest alone:

| field | content |
| :-- | :-- |
| `manifest_version` | version of this manifest format |
| `release` | git ref, full commit SHA, `git describe`, tag, project version, whether the working tree was dirty, and whether the files came from the tree or from git objects |
| `software` | package name, licence, repository URL, Python requirement, optional dependency groups |
| `claims` | schema version, sheet count, and per sheet: id, path, title, quantifier, outcome, evidence types, maturity, model and external validity, review state, sub-hypotheses with their own outcomes, references, the SHA-256 of the sheet, the SHA-256 of its French translation when there is one, and the SHA-256 of every evidence file |
| `experiments` | the experiment/result manifest of issue #24, when present (path, digest, entry count, ids) — `null` otherwise |
| `environment` | Python version and implementation, platform, which optional backends are importable, and the literal seeds found in the example scripts |
| `generated_results` | recorded benchmark outputs shipped in `data/`, with digests |
| `data` | what data a release may contain, and what it must exclude |
| `reconstruction` | the commands that clone, install, verify and re-derive the evidence, and the tolerance policy |

The manifest contains digests, not copies: it proves *which* bytes were
released, and a reader can verify a checkout against it. It is generated
deterministically (sorted keys, no timestamp) so that regenerating it on the
tagged commit produces an identical file; a diff means the release changed.

Suggested layout for a release commit:

```
releases/v1.0.0/
  manifest.json   # python scripts/release_manifest.py --ref v1.0.0 --out ...
  RELEASE_NOTES.md
```

## 4. What a release does not contain

* **No raw hand histories.** Private or restricted exports, and anything
  containing player screen names, hand ids or timestamps that could identify
  a person, are excluded from releases regardless of what an analysis used.
* **No third-party data unless its licence allows redistribution.** A release
  may *reference* a dataset (source, version, access conditions) without
  shipping it; the analysis must then say it cannot be re-run without that
  access.
* **No secrets, credentials or personal notes.**

Software licensing and data licensing are separate questions:

| object | licence |
| :-- | :-- |
| the code, docs and claim sheets in this repository | Apache-2.0 ([LICENSE](../LICENSE), [NOTICE](../NOTICE)) |
| third-party scientific papers, datasets and software cited | their own licences; citation in [REFERENCES.md](REFERENCES.md) is attribution, not a licence grant |
| any derived dataset a future study publishes | declared separately, with its redistribution terms, before release |

## 5. Release notes policy

Every release ships `RELEASE_NOTES.md` with these sections, even when empty:

1. **Changed outcomes.** One line per sheet whose `outcome` changed, with the
   old and new value, the evidence that justified it, and the PR.
2. **Corrected proofs and numbers.** What was wrong, what the corrected value
   is, and which published numbers are superseded. Never silently rewrite a
   number: the old one stays visible in the correction history.
3. **Superseded experiments.** Experiments replaced by a better model or a
   larger sample, and what a reader of the old result should now use.
4. **Review status.** Sheets that moved from `unreviewed` to `in-review` or
   `reviewed`, with the ledger row and the reviewed revision.
5. **Dependency and backend changes.** Optional backends, pinned versions and
   anything that could change a reproduced number.
6. **Compatibility.** Manifest version, schema version and whether older
   manifests can still be read.

## 6. Corrections and history

Corrections are additive. When a released claim turns out to be wrong:

* keep the sheet ID (links must not break) and change its `outcome`;
* record the correction in the release notes and in the sheet's own history
  section, with the date and the reason;
* if a release was archived with a DOI, publish a new version; never move or
  delete the old one;
* if a proof is corrected, keep the erroneous derivation quoted in a
  `Superseded` block so that readers of an older citation can see what
  changed.

## 7. Archival DOI (optional, needs maintainer approval)

An archival service such as Zenodo can mint a DOI for a tagged release. This
is **optional** and is not part of the release criteria:

* creating an account, connecting the repository and publishing a record are
  actions with external effects; they require the maintainer's explicit
  approval each time, and are never done as part of a routine pull request;
* only tagged, public releases may be deposited, never a branch;
* the deposit must contain the manifest, the release notes and the source at
  the tagged commit — and nothing from the exclusion list in section 4;
* a DOI is a persistent identifier. It is **not** peer review, endorsement,
  certification or a claim that the verdicts are correct. Zenodo, or any
  other archive, does not review mathematics. The only signal that a sheet
  was checked by someone else is its `review` field and the
  [review ledger](REVIEW_LEDGER.md).
* if the maintainer never approves a deposit, the release is still citable by
  tag and commit, which is what `CITATION.cff` describes.

## 8. Authorship and contact

`CITATION.cff` lists the repository's only commit identity, the GitHub account
`jejellyroll-fr`, as an entity author because no real name is published, plus
the collective `The poker-claims-lab contributors` from [NOTICE](../NOTICE).
Invited reviewers are credited in the review ledger, not as authors, unless
they ask to be. A maintainer who wants a personal name, an ORCID or a contact
address in the citation adds it to `CITATION.cff`; `tests/test_release.py`
checks that the file stays valid and that its repository URL, licence and
version agree with `pyproject.toml`.
