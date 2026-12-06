<!--
Pre-registration for HEUR-001. Status: DRAFT, NOT REGISTERED.
No solved spots have been evaluated. Registration requires a commit hash, a
UTC date, the named principal investigator and the solver configuration.
-->

# Pre-registration — HEUR-001, does a heuristic generalise?

**Claim sheet:** [HEUR-001](../../claims/HEUR-001.md)
**Kind of claim:** methodological (non-inferiority of a rule on unseen spots)
**Analysis code:** `poker_claims_lab.noninferiority` (`summarise_paired`,
`assess_paired`, `n_per_set_for_power`)

## 0. Registration record

| item | value |
| --- | --- |
| status | **draft — unregistered** |
| registered commit | — |
| registration date (UTC) | — |
| principal investigator | — |
| solver / reference | `equilibrium-v1` (section 3) |
| dataset | solved spots computed from licensed ranges; no hand histories needed |

## 1. The heuristic under test

**H (rule).** *As the preflop aggressor in a single-raised pot, in position on
the flop, when the board is "dry" (no flush draw, no open-ended straight
draw, at most one high card), bet 33 % of the pot with probability 1.*

* observable features: position (in position), preflop action (aggressor),
  board texture class (`dry` by the definition above, computed from the three
  flop cards), no other input;
* action: fixed size 33 % pot, no mixing;
* the rule is fully specified **before** any spot is solved, and is not
  tuned afterwards. Any change is a new preregistration.

### Negative control

**N (deliberately poor rule).** Same conditions, but bet 150 % of the pot
with every hand. The analysis must **fail** N: a test that passes both H and
N measures nothing. N is reported next to H in every table.

### Second rule (breadth, optional)

**H2 (out of position variant).** Same rule, out of position. Tested as a
second comparison, with the Bonferroni divisor below; if H2 is not run, the
divisor drops to 2 and that is recorded.

## 2. Hypotheses

* **H_noninf.** The hold-out EV loss per decision of H exceeds its development
  loss by less than the margin δ = **0.02 bb per decision**, and the hold-out
  loss stays below the ceiling **0.10 bb per decision**.
* **N_fails.** The same test applied to N must reject non-inferiority (or
  exceed the ceiling). If N passes, the design is declared unfit and no
  conclusion about H is published.

Both are stated in bb per decision, not bb/100, because the unit of the test
is the decision.

## 3. Reference policy and baseline

`equilibrium-v1`: a solver run on the same game with the recorded
configuration — two bet sizes (33 % and 75 % pot) plus a check, one raise per
street, ranges from the licensed chart set `ranges-v3`, NashConv ≤ 0.01 bb
per decision, verified with `tests/test_games.py` on the small games. Loss of
a decision = EV(action taken) − EV(best action at that node), both from the
solver's values. Spots where the solver's residual exceeds the threshold are
excluded and counted.

## 4. Design: paired, clustered

* **paired:** a *cell* is (`spot_class`, street, board texture) — features the
  heuristic is allowed to use. Each cell appears once in development and once
  in hold-out, and the pair is the difference of the two cell means. The
  analysis uses the per-pair difference (`summarise_paired`), never the two
  marginal standard errors.
* **clustered:** a board family appears in several decisions; pairs sharing a
  board family are summed into one cluster. The bound uses Student-t with
  `G − 1` degrees of freedom, `G` = number of clusters, not decisions. Board
  families never cross the split (section 6), so pairing is on texture and
  clustering on family.
* **minimum information:** fewer than **10 clusters** or **30 pairs** →
  *inconclusive*, never supported.

## 5. Decision rule

| item | value |
| --- | --- |
| margin δ | 0.02 bb per decision |
| absolute ceiling | 0.10 bb per decision hold-out loss |
| α (one-sided) | 0.025 |
| comparisons (Bonferroni divisor) | 3 (H, H2, N) |
| interval method | paired, cluster-robust SE, Student-t with G−1 df |
| supported when | upper bound of degradation < δ **and** upper bound of hold-out loss < ceiling |
| fails when | lower bound of degradation > δ **or** lower bound of hold-out loss > ceiling |
| otherwise | inconclusive |

An interval that touches δ is inconclusive. "Not significantly worse" is
never reported as "as good".

## 6. Split, leakage, power

* development/hold-out split by **board family**, not by decision; a family
  is either entirely in development or entirely in hold-out;
* suit-isomorphic boards are one family (suits canonicalised before
  splitting), so `AsKs7d` and `AhKh7c` cannot straddle the split;
* repeated boards and shared runouts stay inside one family;
* no hold-out family is used to define "dry", to choose the size, or to set
  δ; the texture definition is written above and frozen;
* power: with paired differences of sd 0.25 bb and δ = 0.02, 
  `n_per_set_for_power(0.25, 0.02) ≈ 4 800` pairs for 80 % power at α = 0.025;
  if the per-board clustering gives a design effect of 1.6 the target becomes
  7 700 pairs. The study declares the achievable number **before** looking at
  results; below the minimum information floor the outcome is inconclusive.

## 7. Sensitivity and multiplicity

* δ/2 and 2δ; ceiling 0.05 and 0.20; bet size 50 % instead of 33 %;
* dry-board definition with one high card vs two;
* three comparisons (H, H2, N) share α = 0.075 with Bonferroni
  (α = 0.025 each); all are reported whether or not they pass;
* the per-cell losses, cluster counts, exclusions and solver residuals are
  published with the verdict.

## 8. Deviation log

| date | deviation | reason | effect |
| --- | --- | --- | --- |
| — | — | — | — |

## 9. Publishing a failing heuristic

If H is not non-inferior, that is the result and it is published in full: a
heuristic that does not generalise is exactly what this framework exists to
detect. HEUR-001 remains `not-assessed` until this registration is committed
and the solved spots exist; the synthetic example is not evidence about any
real rule.
