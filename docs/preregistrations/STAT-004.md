<!--
Pre-registration for STAT-004. Status: DRAFT, NOT REGISTERED.
No data has been opened. Registration requires a commit hash, a UTC date and
the named principal investigator in section 0.
-->

# Pre-registration — STAT-004, concentration of EV by spot

**Claim sheet:** [STAT-004](../../claims/STAT-004.md)
**Kind of claim:** prevalence (a share of expected value)
**Data contract:** [DATA_CONTRACT.md](../DATA_CONTRACT.md), taxonomy
`spot-taxonomy-v1`.

## 0. Registration record

| item | value |
| --- | --- |
| status | **draft — unregistered** |
| registered commit | — |
| registration date (UTC) | — |
| principal investigator | — |
| dataset and licence | — (authorised access not obtained) |
| reference policy | `equilibrium-v1` (fixed below) |

## 1. Hypothesis

**H.** For a player in the studied population, about 20 % of spots carry
about 80 % of the player's expected value.

Registered operational form: the top 20 % of strata, ranked by the **positive
part** of their expected contribution, carry between **70 % and 90 %** of the
total positive contribution, in bb/100, per player, with the reference
policy of section 3.

The claim is per player, not per population. The primary analysis is the
**distribution across players** of each player's top-20 % share (median and
interquartile range), not a pooled curve, because a pooled curve can look
concentrated when individual players are not.

## 2. What is measured

* **unit of observation:** one decision, identified by `decision_id`;
* **stratum:** `spot_class` of the fixed taxonomy;
* **contribution:** `ev_loss_bb` with its sign flipped
  (`contribution = -ev_loss_bb`): the EV of the action taken minus the
  reference policy's best action, per decision, in bb;
* **stratum impact:** mean contribution per decision × decisions per 100
  hands = bb/100, using the same denominator for every stratum;
* **taxonomy granularity:** `spot-taxonomy-v1` only; a coarser regrouping
  (12 labels → 6, merging preflop spots) is a pre-declared sensitivity
  analysis, not a second attempt at the primary test.

## 3. Reference policy

`equilibrium-v1`: an equilibrium approximation computed outside this
repository, with a recorded solver, tree, ranges, bet-size abstraction and a
reported NashConv ≤ 0.01 bb per decision. Decisions outside the abstraction
are **not** exported (missing, counted). The reference policy is fixed
before the data is opened; a second policy (`population-v1`) is reported only
as a sensitivity analysis and cannot rescue a failing primary result.

## 4. Sparse strata and undefined outcomes

* minimum `MIN_DECISIONS = 200` per stratum per player; strata below it are
  pooled into `other` with `spots.pool_sparse`, as pre-declared;
* strata with a non-positive total count as 0 in the positive part; a player
  with no positive contribution at all has an **undefined** concentration
  and is reported as undefined, never as 0 % or 100 %;
* the cluster bootstrap (10 000 resamples, 90 % interval, seed `2026`)
  reports the valid and invalid resample counts; if fewer than **90 %** of
  resamples are defined, no interval is reported and the outcome is
  inconclusive;
* ranking by estimated impact overstates concentration, so the interval is
  reported next to the estimate and sparse strata are pooled *before*
  ranking. This bias is stated in the result, not hidden.

## 5. Decision rule

| observation | outcome reported |
| --- | --- |
| median player's 90 % interval inside 70-90 %, and at least 75 % of players have intervals overlapping that band | **supported within the studied population** |
| median interval entirely below 70 % | **contradicted** (the corpus's weaker form in STAT-004 still holds) |
| median interval entirely above 90 % | **contradicted** (the 20 % label is wrong; report the true share) |
| anything else, including undefined concentration or too few valid resamples | **inconclusive** |

No verdict is reported from a pooled curve alone.

## 6. Split and leakage

* development: the first half of each player's sessions in the window;
  holdout: the second half, by **session**, strictly later;
* no `session_id` or `board_family` appears in both splits
  ([validator](../DATA_CONTRACT.md#4-leakage-guards));
* the taxonomy, pooling threshold, band and reference policy are fixed
  before the holdout is opened; the development half is used only to check
  that the pipeline runs, never to tune the band;
* repeated boards and suit-isomorphic boards are one `board_family`, so they
  cannot straddle the split;
* players are clustered, not decisions: the bootstrap resamples sessions
  within player, then players.

## 7. Uncertainty and multiplicity

* primary: median player top-20 % share with a 90 % interval (player-level
  bootstrap over the session-resampled curves);
* sensitivity: top fraction 10 % / 20 % / 30 %; band 70-90 % vs a
  pre-declared alternative band 60-90 %; granularity 12 vs 6 strata; stakes
  `NL25-50` vs `NL100-400`;
* multiplicity: the primary test is one-sided in the sense that it has a
  pre-declared band; the four sensitivity analyses are reported as such and
  cannot change the primary outcome;
* all intervals are reported with the estimator, never instead of it.

## 8. Power

A simulation with 40 players × 400 sessions × 20 decisions per session,
under equal true strata (true share 20 %) and under a known 80/20 generator,
is run before the real analysis; the procedure must recover the known share
within its interval in at least 85 % of replicates, otherwise the pipeline is
declared unfit and the study is inconclusive. That check is
`examples/stat004_spot_ev_concentration.py` plus the synthetic fixtures, and
it uses synthetic data only.

## 9. Deviation log

| date | deviation | reason | effect |
| --- | --- | --- | --- |
| — | — | — | — |

## 10. Outcomes that will be published

Supported, contradicted and inconclusive results are all published with the
same tables: per-player shares, intervals, valid/invalid resample counts,
exclusions, and the sensitivity analyses. STAT-004 remains `not-assessed`
until this registration is committed and the analysis is run on authorised
data.
