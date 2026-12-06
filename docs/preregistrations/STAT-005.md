<!--
Pre-registration for STAT-005. Status: DRAFT, NOT REGISTERED.
No data has been opened. Registration requires a commit hash, a UTC date and
the named principal investigator in section 0.
-->

# Pre-registration — STAT-005, recoverable EV loss and study priority

**Claim sheet:** [STAT-005](../../claims/STAT-005.md) (sub-hypotheses
STAT-005-a and STAT-005-b)
**Kinds of claim:** STAT-005-a = prevalence; STAT-005-b = methodological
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
| reference policy | `equilibrium-v1` (as in STAT-004) |

## 1. Two propositions, two outcomes

The sheet's sentence joins a prevalence claim and a rule for choosing what
to study. They are registered, analysed and reported **separately**
(STAT-005-a and STAT-005-b). Neither can support the other.

* **STAT-005-a (prevalence).** About 20 % of spots carry about 80 % of a
  player's **recoverable** EV loss.
* **STAT-005-b (methodological).** The most frequent spots should be studied
  first.

STAT-005-b is not an empirical claim about players and cannot be settled by
measuring losses at all: it depends on how much of a loss study recovers and
how long it takes. It is registered here only to fix what an observational
study *can* say and what needs a different design.

## 2. STAT-005-a: estimand and rules

* **loss:** `ev_loss_bb` where positive, i.e. the EV given up against
  `equilibrium-v1`; gains are not netted against losses (a large gain in one
  spot must not hide a large loss in another);
* **stratum impact:** loss per occurrence × occurrences per 100 hands =
  bb/100 of avoidable loss, same denominator for every stratum;
* **recoverable:** an assumed fraction `r` per stratum, declared in the
  analysis as an assumption with a sensitivity range (0.25 / 0.5 / 0.75).
  `r` is **not** measured by this study;
* **band:** top-20 % share of total avoidable loss inside **70-90 %**,
  90 % cluster-bootstrap interval (10 000 resamples, seed `2026`, sessions as
  clusters), with the same sparse-stratum pooling as STAT-004
  (`MIN_DECISIONS = 200`) and the same undefined-outcome rule (no positive
  loss total → undefined);
* **decision rule:** supported / contradicted / inconclusive exactly as
  STAT-004 section 5, applied to avoidable loss instead of signed EV;
* **multiplicity:** one primary band; granularity, `r` and stake splits are
  sensitivity analyses that cannot change the primary outcome.

## 3. STAT-005-b: what is registered

**Observational part (this study).** Test whether frequency ranks impact. For
each player, compute the Spearman rank correlation between `spot_class`
frequency and `spot_class` impact (bb/100). The preregistered reading:

| observation | reading |
| --- | --- |
| rank correlation ≥ 0.9 | frequency is a *usable proxy* for impact on this population (not that it is optimal) |
| 0.5 ≤ ρ < 0.9 | frequency orders spots imperfectly; study priority requires impact |
| ρ < 0.5 | frequency does not order impact; "study the most frequent spots first" is contradicted |

**Decision-theoretic part (a different design).** The priority score is
`f × ℓ × r / h`, with `h` = study hours. Because `r` and `h` are learning
parameters, a claim that studying frequent spots first improves results
faster requires a **prospective, controlled learning study** (randomised
assignment of study material, pre-registered outcome measure). That study is
not registered here, has no data, and no result from the present analysis
may be presented as evidence for it.

## 4. Population, split and leakage

* population as STAT-004: NLHE cash games, `NL25`-`NL400`, one year, players
  with at least 50 000 hands;
* development: first half of sessions; holdout: second half, strictly later,
  disjoint `session_id` and `board_family` (validator-enforced);
* no `r` or `h` value is estimated from the holdout;
* excluded: spots where the reference policy has no value (counted), players
  under the volume floor (counted), and any decision whose `spot_class` is
  not in the fixed taxonomy (rejected by the contract).

## 5. Uncertainty, power, multiplicity

* intervals: session-level cluster bootstrap within player, then across
  players; 90 % intervals; valid/invalid resample counts published;
* power: the same pre-analysis simulation as STAT-004 must recover a known
  80/20 avoidable-loss generator in ≥ 85 % of replicates before real data is
  analysed;
* multiplicity: one primary outcome per sub-hypothesis, Bonferroni α = 0.025
  when both are claimed; the rank-correlation test for STAT-005-b is
  two-sided at 5 %, reported with its interval.

## 6. Deviation log

| date | deviation | reason | effect |
| --- | --- | --- | --- |
| — | — | — | — |

## 7. Outcomes that will be published

All four combinations are published: concentration supported or not, and
frequency a usable proxy or not. An undefined concentration, or a population
where the reference policy covers too few decisions, is reported as
inconclusive with the exclusion counts. STAT-005-a stays `not-assessed` until
authorised data exists; STAT-005-b's arithmetic counter-example stands
independently and is already recorded in the sheet.
