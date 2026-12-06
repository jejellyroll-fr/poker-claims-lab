# Pre-registration template

**Pre-registering** means writing down, *before* looking at the data, exactly
what will be measured and what result would count as success. Then nobody,
including the author, can move the goalposts after seeing the numbers.

Copy this file into the pull request (or a file under `studies/`) and fill it
in. Commit it **before** the hold-out data is opened. Anything changed after
that point must be reported as a deviation, with the reason.

```mermaid
flowchart LR
    A[Fill in this template] --> B[Commit it<br/>date + hash]
    B --> C[Open the development data<br/>design / tune]
    C --> D[Open the hold-out data<br/>run the analysis once]
    D --> E[Report every outcome,<br/>including deviations]
```

## 1. Hypothesis

* Hypothesis, as a neutral stand-alone sentence (see the
  [editorial policy](EDITORIAL_POLICY.md)):
* Claim sheet id:
* Kind of claim: ☐ non-inferiority (not worse by more than δ) ☐ equivalence
  (no difference either way, within ±δ) ☐ superiority

## 2. What is evaluated

* Heuristic or policy, with the exact rule (features → action/frequency):
* Observable features it uses:
* Baseline policy it is compared with: ☐ equilibrium approximation (which
  solver, abstraction, convergence level) ☐ exploitative reference (which
  population model)
* Target population (game, format, stakes, stack depths):

## 3. Metric

* Loss metric (e.g. EV loss per decision against the baseline):
* Units (e.g. bb per decision, bb/100):
* Weighting of decisions or spots (equal, by frequency…):
* Independent unit for uncertainty (decision, hand, board, session, player):

## 4. Decision rule

| item | value |
| --- | --- |
| margin δ (largest degradation that does not matter), in units above | |
| absolute ceiling on the hold-out loss | |
| significance level α (one-sided) | |
| number of heuristics / subgroups tested (Bonferroni divisor) | |
| confidence method (normal approximation, cluster-robust SE, bootstrap…) | |

Outcome classes, as in [HEUR-001](../claims/HEUR-001.md):

* **supported within margin**: upper bound of the degradation < δ, and upper
  bound of the hold-out loss < ceiling;
* **fails**: lower bound of the degradation > δ, or lower bound of the
  hold-out loss > ceiling;
* **inconclusive**: anything else. An interval touching δ is inconclusive.

A non-significant difference is never read as "no difference".

## 5. Data and split

* Data source, licence and anonymisation:
* How spots are split into development and hold-out sets (by a variable the
  heuristic does not use):
* How leakage is prevented (no hold-out spot used to design or tune):
* Sample size per set, and the power it gives
  (`poker_claims_lab.noninferiority.power_non_inferiority`):

## 6. Report

Report all of: the degradation and its interval, both mean losses, sample
sizes and number of clusters, the outcome class, sensitivity to the margin
(e.g. δ/2 and 2δ), and every deviation from this plan.

## Design, minimum information and multiplicity

Fix these before the data is opened; they are part of the registration, not
of the analysis.

* **Design.** *Independent* (one unrelated decision per unit), *clustered*
  (decisions that share a board, hand, session or player are summed per
  cluster, and the number of clusters drives the bound) or *paired* (each
  hold-out decision is matched to its development counterpart, and the
  per-pair difference is analysed, never the two marginal standard errors).
  Never pass paired data through the independent path.
* **Minimum information.** State the floor: at least 10 clusters or 30
  decisions, unless a lower floor is registered in advance. Below the floor
  the outcome is *inconclusive*, never *supported*.
* **Absolute loss ceiling.** A degradation inside the margin is not enough if
  the hold-out loss itself is too high: register the ceiling and the loss
  metric, in explicit units (bb per decision).
* **Multiplicity.** Register the number of comparisons and the correction
  (Bonferroni divides alpha by it), including every subgroup reported.
* **Design effect.** Inflate the power calculation by 1 + (m - 1) x ICC for
  clusters of m decisions. Multiway clustering (board and player) is not
  implemented: use the coarser single factor and say so.
