# v0.1.1 — release with the manifest inside the tag

v0.1.1 fixes the packaging of [v0.1.0](../v0.1.0/RELEASE_NOTES.md): the
manifest now ships inside the tagged commit, so checking out the tag gives a
tree that can be verified against the manifest it contains. No claim, evidence
file, benchmark or verdict changed.

Cite the tag and the manifest, not `main`:

```
poker-claims-lab v0.1.1 (commit and digests in manifest.json),
https://github.com/jejellyroll-fr/poker-claims-lab
```

## 1. Changed outcomes

None. The corpus is the same sixteen sheets as v0.1.0:

| outcome | sheets |
| :-- | :-- |
| `contradicted` | EV-001, EV-002, EV-003, EXP-001, STAT-003, COMPLEX-001 |
| `conditional` | GTO-001, GTO-002, GTO-003, STAT-002, ICM-001 |
| `not assessed` | EQ-001, STAT-001, STAT-004, STAT-005, HEUR-001 |

The package version moved from 0.1.0 to 0.1.1 to mark the packaging change;
that is the only difference a reader of a sheet can see.

## 2. Corrected proofs and numbers

None. No published number and no derivation changed. The evidence scripts,
their seeds and the recorded benchmark outputs are bit-for-bit the ones of
v0.1.0.

## 3. Superseded experiments

None. The superseded artifact is v0.1.0 itself as a *release*: its tag does not
contain the manifest, so it cannot be verified from a checkout alone. Its
notes, and this section, stay visible; the manuscript content is unchanged and
the v0.1.0 tag is not moved or deleted.

## 4. Review status

**All sixteen sheets remain `unreviewed`.** Tests and CI are author
self-audit; they never change the `review` field. The
[review ledger](../../docs/REVIEW_LEDGER.md) lists every sheet with no
reviewer, no reviewed commit and no findings.

## 5. Dependency and backend changes

None. No required runtime dependency; Python 3.11, 3.12 and 3.13 are tested.
The optional backends (`poker_eval`, `open_spiel==2.0.2`) and the pins that
reproduce the recorded cross-validation fixture are unchanged.

## 6. Compatibility

* Manifest version 1, claim schema version 2.
* `release.commit` in the manifest is the tagged commit's parent: the manifest
  cannot contain the SHA of the commit that contains it. The tagged commit
  differs from it only by `releases/v0.1.1/manifest.json`, and
  `tests/test_release.py` checks that, together with every digest against the
  tagged tree.
* Reconstructing this release needs only Python and git; the manifest's
  `reconstruction` block lists the commands.

## What this release is not

It is not peer review, not an endorsement, and not a claim that the verdicts
are correct. It contains no hand histories and no player-identifying material.
No DOI was assigned: depositing a release needs the maintainer's explicit
approval, which was not given.
