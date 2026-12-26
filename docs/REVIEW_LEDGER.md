# Review ledger

Every claim sheet appears in this ledger, whether or not anyone has reviewed
it. One row per sheet; add a row when a review or a challenge happens, and
never change a sheet's `review` field to `reviewed` without a matching row
here. `poker_claims_lab check` fails when a sheet is missing from this table,
and `poker_claims_lab review` prints the current state.
`python -m poker_claims_lab check` runs the same code when the environment's
scripts directory is not on `PATH`.

A row counts as an independent review only when:

* the reviewer is not the sheet's author, and is a person (an AI, a second
  run of the same CI, or the author re-reading their own work does not count);
* the row names the commit (or tag) that was reviewed;
* the row links the pull request, issue or document holding the findings;
* the findings are resolved, or the unresolved ones are listed in the sheet.

## How to review a sheet

Use this checklist against the revision named in the ledger. It is the
checklist issue #20 asked for, and the pull-request template mirrors it.

1. **Quantifier.** Does `claim` say *all*, *some*, *about X %*, *better than*,
   or *how to study*? Does the sheet's `quantifier` match it?
2. **Strongest form.** Is `strongest_form` really the strongest reasonable
   reading of the hypothesis, or a weaker statement that is easier to refute?
3. **Counter-example validity.** Does the counter-example actually satisfy
   every hypothesis of the claim (same game, same units, same information)?
4. **Derivation.** Re-derive the formulas independently; check units, signs,
   boundary cases and the direction of every inequality.
5. **Model scope.** Are the assumptions complete? Is the conclusion claimed
   only inside them? Is `model_validity` honest (exact versus approximate)?
6. **External validity.** Is a model result presented as a fact about real
   players? `external_validity` must say `tested` only with real data.
7. **Evidence type.** Does `evidence_types` match what the sheet really uses?
   A simulation is not a proof; a synthetic example is not empirical data.
8. **Reproducibility.** Do the listed commands run from a clean checkout, with
   the stated seeds and tolerances, and give the published numbers?
9. **Alternative explanations.** Is there a simpler explanation of the same
   numbers? Are the positive controls in place?
10. **Translation fidelity.** Do the English and French sheets agree on every
    number, scope and limitation? (`check` verifies structure, not meaning.)
11. **Editorial policy.** No identifying names, links or quotes
    ([EDITORIAL_POLICY.md](EDITORIAL_POLICY.md)).

## Ledger

| sheet | scope of review | reviewer | commit | evidence | state |
| :-- | :-- | :-- | :-- | :-- | :-- |
| [EV-001](../claims/EV-001.md) | full sheet | — | — | — | `unreviewed` |
| [EV-002](../claims/EV-002.md) | full sheet | — | — | — | `unreviewed` |
| [EV-003](../claims/EV-003.md) | full sheet | — | — | — | `unreviewed` |
| [EQ-001](../claims/EQ-001.md) | full sheet | — | — | — | `unreviewed` |
| [GTO-001](../claims/GTO-001.md) | full sheet | — | — | — | `unreviewed` |
| [GTO-002](../claims/GTO-002.md) | full sheet | — | — | — | `unreviewed` |
| [GTO-003](../claims/GTO-003.md) | full sheet | — | — | — | `unreviewed` |
| [EXP-001](../claims/EXP-001.md) | full sheet | — | — | — | `unreviewed` |
| [EXP-002](../claims/EXP-002.md) | full sheet | — | — | — | `unreviewed` |
| [STAT-001](../claims/STAT-001.md) | full sheet | — | — | — | `unreviewed` |
| [STAT-002](../claims/STAT-002.md) | full sheet | — | — | — | `unreviewed` |
| [STAT-003](../claims/STAT-003.md) | full sheet | — | — | — | `unreviewed` |
| [STAT-004](../claims/STAT-004.md) | full sheet | — | — | — | `unreviewed` |
| [STAT-005](../claims/STAT-005.md) | full sheet | — | — | — | `unreviewed` |
| [HEUR-001](../claims/HEUR-001.md) | full sheet | — | — | — | `unreviewed` |
| [ICM-001](../claims/ICM-001.md) | full sheet | — | — | — | `unreviewed` |
| [COMPLEX-001](../claims/COMPLEX-001.md) | full sheet | — | — | — | `unreviewed` |

**None of the 17 sheets has been independently reviewed yet.** The author's
own checks, the test suite and the CI runs are *author self-audit*: they raise
the maturity to `provisional`, never to `established`, and they never change
`review`. The corpus stays `unreviewed` until a person who did not write a
sheet records a review above.

## What "independent" does not mean

| not a review | why |
| :-- | :-- |
| the same test suite passing again | it exercises the author's own code with the author's own assumptions |
| a language model reading the sheet | no accountability, no reproduction, may share the author's blind spots |
| a review of a different revision | the verdict may have changed since |
| the author checking the French translation | same author, same argument |
