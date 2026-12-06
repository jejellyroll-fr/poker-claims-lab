<!--
Pre-registration for STAT-001. Status: DRAFT, NOT REGISTERED.
No data has been opened. Registration requires a commit hash, a UTC date and
the named principal investigator, recorded in section 0 before any analysis.
-->

# Pre-registration — STAT-001, concentration of profits and skill

**Claim sheet:** [STAT-001](../../claims/STAT-001.md)
**Kind of claim:** prevalence (share of profits) + methodological (does
concentration identify skill?)
**Data contract:** [DATA_CONTRACT.md](../DATA_CONTRACT.md), taxonomy
`spot-taxonomy-v1` (only `spot_class` is needed for the descriptive part).

## 0. Registration record

| item | value |
| --- | --- |
| status | **draft — unregistered** |
| registered commit | — |
| registration date (UTC) | — |
| principal investigator | — |
| dataset and licence | — (requires written consent/licence; not obtained) |
| analysis code revision | — |

Nothing below may change after the registration commit without a row in
the deviation log (section 9).

## 1. Hypotheses, stated separately

The sheet's original sentence mixes two propositions. They are registered
and reported **separately**; neither may be used to support the other.

* **H1 (descriptive, prevalence).** In the studied population and window,
  the top 20 % of players by net winnings hold between **70 % and 90 %** of
  total positive net winnings.
* **H2 (methodological).** Concentration of winnings is evidence of skill,
  operationalised as: player results **persist** across two disjoint
  periods more than the zero-skill null allows.

H1 can be supported, contradicted or inconclusive on its own. H2 fails even
if H1 holds, and H1 is not needed for H2.

## 2. Population and data

* online NLHE cash games, 6-max and full ring, stakes `NL25`-`NL400`;
* one calendar year, split into period A (months 1-6) and period B (7-12);
* players with at least **50 000 hands** in each period (unequal volume is
  handled by section 6);
* rake is the actual rake taken, exported per pot; net winnings are after rake;
* excluded: tournaments, fast-fold variants, play money, house accounts,
  accounts with a recorded self-exclusion or returned-funds flag;
* the population is a **census of the export**, not a sample of all poker:
  no claim extends beyond it.

## 3. Estimands and units

| quantity | unit | definition |
| --- | --- | --- |
| net winnings per player | bb | sum over the period, after rake |
| positive total | bb | sum of positive player results only |
| top-20 % share | fraction of positive total | largest `ceil(0.2 n)` players' winnings / positive total |
| persistence | Pearson correlation | period A result vs period B result, same players |
| volume | hands | `volume_hands` per player per period |

Denominators are stated with every share: a share of the positive total, not
of the net total (which can be zero or negative). Signed results are reported
as net plus positive and negative parts, never as a share of a signed total.

## 4. Zero-skill null and decision rules

The null is simulated, not assumed: for each replicate, draw every player's
result as normal with the **observed per-player standard deviation** and the
**observed volume** (`population.simulate_results`), with zero skill. This
matters: a 100 bb/100 spread with unequal volumes already produces
concentration.

| proposition | supported when | contradicted when | otherwise |
| --- | --- | --- | --- |
| H1 band | top-20 % share inside 70-90 % with its 90 % interval inside 70-90 % | interval entirely below 70 % or entirely above 90 % | inconclusive |
| H2 skill | observed persistence ≥ 95th percentile of the matched zero-skill null **and** it exceeds the null median by at least 0.10 | persistence ≤ null median + 0.02, or ≤ 0 | inconclusive |

Both propositions are reported whether or not they are supported. A
concentrated but non-persistent population supports neither.

## 5. Split and leakage

* H1 uses period A only; period B is the confirmatory replica and must agree
  in direction. A disagreement between periods is reported, and the band
  verdict is the more conservative of the two.
* H2 necessarily uses both periods; that is its design, and it is why H2 is
  the only part that speaks about skill.
* players are matched on `player_id`; a player who changes alias within the
  window is one player, joined on the hashed id;
* repeated opponents are a dependency, not a replication: the interval for
  persistence is a **player-level bootstrap**, not a decision-level one;
* no player is removed because their result is extreme.

## 6. Unequal volume, survivorship, missingness

* unequal volume: the null simulation uses each player's own `volume_hands`,
  so volume cannot masquerade as skill;
* survivorship: players who stop before period B are reported and excluded
  from H2 (with the count), because persistence cannot be measured for them;
  their H1 contribution is reported separately;
* missing sessions: a player with fewer than the pre-registered volume is
  excluded, and the excluded count is published;
* rake: net of rake everywhere; a rake-free sensitivity analysis is reported
  but is not the primary result.

## 7. Uncertainty and multiplicity

* intervals: player-level bootstrap, 10 000 resamples, seed `2026`;
* H1 band: 90 % interval; H2: one-sided 5 % against the simulated null, using
  the 95th percentile of 10 000 zero-skill replicates;
* multiplicity: two propositions, Bonferroni (α = 0.025 each) when both are
  claimed together; the individual results are still reported at 0.05;
* sensitivity: stakes (`NL25-50` vs `NL100-400`), 6-max vs full ring, top
  fraction 10 % / 20 % / 30 %, and a 20 % / 30 % volume threshold.

## 8. Power

Concentration is a descriptive quantity; no power calculation is claimed for
H1. For H2, with 300 players and a true correlation of 0.15 against a null
whose 95th percentile is near 0.10 at this sample size, power is computed
from the simulated null and reported with the result. The minimum sample is
**200 players with 50 000 hands in each period**; below it the study is
inconclusive by construction.

## 9. Deviation log

| date | deviation | reason | effect on the verdict |
| --- | --- | --- | --- |
| — | — | — | — |

## 10. Publishing an unflattering outcome

"Concentration is luck, not skill" and "the data cannot tell" are both
publishable and will be published with the same care as a supporting result.
STAT-001 stays `not-assessed` until this registration is committed **and**
the analysis is run; it does not become `contradicted` merely because the
tooling exists.
