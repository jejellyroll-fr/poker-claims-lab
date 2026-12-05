<!--
+++
id = "STAT-004"
title = "About 20 % of spots generate about 80 % of expected value"
claim = "Approximately 20 % of decision situations (spots) generate approximately 80 % of a player's expected value."
status = "open"
review = "unreviewed"
scope = "NLHE cash games, by stake, format and population; one player's (or a population's) decisions grouped into a mutually exclusive spot taxonomy."
assumptions = [
  "Spots form a mutually exclusive taxonomy with a fixed observation unit (one decision); no decision and no EV is counted in two spots or on two streets.",
  "The EV measured is the expected net contribution of each decision under a stated policy or model, relative to an explicit baseline, in bb/100. It is neither realised profit nor avoidable EV loss (STAT-005).",
  "Per-spot contribution = occurrence rate x conditional expected contribution, with the same denominator (per 100 hands) for every spot.",
  "Contributions are signed. Positive and negative parts are reported separately, each with its own denominator; a share of a signed net total is not used.",
  "What counts as 'approximately 80 %' is a band fixed before the data is seen (the example uses 70-90 %, an illustration).",
  "Uncertainty is estimated by resampling the independent unit (hand, session or player), not individual decisions.",
  "The synthetic cases are illustrations, not measurements of real players.",
]
method = "Pre-registered concentration curve of per-spot EV contributions, positive and negative parts separately, with a cluster bootstrap interval for the top-20 % share compared with a pre-registered band; sensitivity to granularity and stakes; validation on a disjoint sample. Checked first on synthetic equal, concentrated, signed and zero-total cases."
evidence = ["examples/stat004_spot_ev_concentration.py", "tests/test_spots.py"]
references = []
+++
-->
<!-- BEGIN GENERATED HEADER: edit the front matter above, then run `python -m poker_claims_lab render` -->
<div align="center">

# STAT-004 · About 20 % of spots generate about 80 % of expected value

<img alt="verdict: Open" src="https://img.shields.io/badge/verdict-Open-8c959f?style=for-the-badge"> <img alt="review: unreviewed" src="https://img.shields.io/badge/review-unreviewed-8c959f?style=for-the-badge">

[← all claims](../README.md#the-corpus) · [how verdicts are reached](../docs/PROTOCOL.md)

</div>

> 💬 **Claim under test**
>
> *Approximately 20 % of decision situations (spots) generate approximately 80 % of a player's expected value.*

**Verdict:** ⚪ **Open**. Not assessed yet: tooling or data still missing. **Review:** unreviewed, not yet checked by a second contributor.

| 🗂️ **At a glance** | |
| :-- | :-- |
| 🎯 **Scope** | NLHE cash games, by stake, format and population; one player's (or a population's) decisions grouped into a mutually exclusive spot taxonomy. |
| 🧪 **Method** | Pre-registered concentration curve of per-spot EV contributions, positive and negative parts separately, with a cluster bootstrap interval for the top-20 % share compared with a pre-registered band; sensitivity to granularity and stakes; validation on a disjoint sample. Checked first on synthetic equal, concentrated, signed and zero-total cases. |
| 📂 **Evidence** | [`examples/stat004_spot_ev_concentration.py`](../examples/stat004_spot_ev_concentration.py) · [`tests/test_spots.py`](../tests/test_spots.py) |
| 📚 **References** | — |

<details>
<summary>📌 <b>Assumptions the verdict depends on</b> (7)</summary>

1. Spots form a mutually exclusive taxonomy with a fixed observation unit (one decision); no decision and no EV is counted in two spots or on two streets.
2. The EV measured is the expected net contribution of each decision under a stated policy or model, relative to an explicit baseline, in bb/100. It is neither realised profit nor avoidable EV loss (STAT-005).
3. Per-spot contribution = occurrence rate x conditional expected contribution, with the same denominator (per 100 hands) for every spot.
4. Contributions are signed. Positive and negative parts are reported separately, each with its own denominator; a share of a signed net total is not used.
5. What counts as 'approximately 80 %' is a band fixed before the data is seen (the example uses 70-90 %, an illustration).
6. Uncertainty is estimated by resampling the independent unit (hand, session or player), not individual decisions.
7. The synthetic cases are illustrations, not measurements of real players.

</details>

<!-- END GENERATED HEADER -->

## Claim

The hypothesis tested here: *about 20 % of decision situations generate
about 80 % of expected value*. It is an independently stated research
hypothesis, not a measured fact, not a quotation and not an assessment of
any particular speaker. No 80/20 ratio is assumed.

It is **not** the same question as:

* [STAT-001](STAT-001.md): profits concentrated across **players**;
* [STAT-005](STAT-005.md): **avoidable EV loss** across spots, and what to
  study first.

## In plain words

* A **spot** is a type of decision ("button open, 100 bb deep", "big blind
  facing a river overbet"…).
* The **EV contribution** of a spot is how much expected value the
  player's decisions in that spot add per 100 hands, compared with a stated
  baseline. It can be **negative**: some spots cost money.
* The claim says: rank the spots by contribution, take the top fifth, and
  they hold about four fifths of the total.

```mermaid
flowchart LR
    D["decisions<br/>(one per row)"] --> T["spot taxonomy<br/>each decision → exactly one spot"]
    T --> C["per-spot contribution<br/>rate × EV per occurrence (bb/100)"]
    C --> P["positive part<br/>its own total"]
    C --> N["negative part<br/>its own total"]
    P --> S["top-20 % share<br/>with a cluster bootstrap interval"]
    N --> S2["top-20 % share<br/>of the losses"]
    S --> B{"inside the<br/>pre-registered band?"}
```

## Why signed EV needs care

A "20/80" curve works for quantities that are all positive. EV
contributions are not. Four synthetic cases of 10 spots (bb/100) show the
problem and the fix:

| case | contributions | net | positive part: top-20 % share | negative part: top-20 % share | share of the **net** (not used) |
| --- | --- | ---: | ---: | ---: | ---: |
| A equal | 1 × 10 | +10 | 20 % | none | 20 % |
| B concentrated | 40, 40, 2.5 × 8 | +100 | 80 % | none | 80 % |
| C signed | 5, 3, 2, 0 × 5, −1, −4 | +5 | 80 % | 100 % | **160 %** |
| D zero net | 3, 2, 0 × 6, −2, −3 | 0 | 100 % | 100 % | **undefined** |

In case C the top two spots "hold 160 % of the EV", because the negative
spots pull the net total down. In case D the net is zero and no share can
be computed. Reporting the **positive and negative parts separately**, each
with its own denominator, gives meaningful numbers in every case.

```mermaid
xychart-beta
    title "Case C: contribution of each spot (bb/100)"
    x-axis ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9", "S10"]
    y-axis "bb/100" -5 --> 6
    bar [5, 3, 2, 0, 0, 0, 0, 0, -1, -4]
```

## Measuring it: a synthetic dress rehearsal

Before any real data, the full method runs on synthetic decision records:
1,000 sessions of 20 decisions, 10 spots, each session with its own random
shift (decisions in the same session are correlated). The true top-20 %
share is 64 %.

| measurement | top-20 % share | 90 % interval |
| --- | ---: | --- |
| all sessions, 10 spots | 62 % | 53 %–73 % |
| same decisions, 5 coarser spots (true 41 %) | 42 % | 36 %–50 % |
| development half of the sessions | 60 % | 50 %–75 % |
| hold-out half of the sessions | 62 % | 51 %–76 % |

What this shows:

* **The interval matters.** With the pre-registered band of 70–90 % for
  "about 80 %", the interval 53–73 % overlaps the band. The verdict is
  **inconclusive**, not "80/20 confirmed" and not "refuted".
* **Granularity matters.** The same decisions grouped into 5 spots instead
  of 10 give 42 % instead of 62 %. The taxonomy must be fixed in advance.
* **The independent unit is the session**, not the decision: the interval
  comes from resampling whole sessions (a *cluster bootstrap*). Over 40
  seeds, these 90 % intervals contained the true value 95 % of the time
  with 1,000 sessions.
* A **disjoint split** (development / hold-out sessions) checks that the
  result is not an accident of one sample.

## Protocol for real data

1. Pre-register ([template](../docs/PREREGISTRATION_TEMPLATE.md)): the spot
   taxonomy, the EV estimator and its baseline, the denominator (bb/100),
   the band that counts as "about 80 %", the independent unit, and the
   development / hold-out split.
2. Start with offline NLHE cash-game hand histories, by stake, format and
   population (FPDB-3 import, roadmap). Rake, sampling and selection must be
   documented.
3. For each spot, estimate the occurrence rate and the conditional expected
   contribution, then the contribution in bb/100.
4. Report the net total, the positive part and the negative part, the
   concentration curve of each, and the top-20 % share with a cluster
   bootstrap interval.
5. Check sensitivity to granularity and stakes, and validate on the
   hold-out sample. No threshold is tuned after looking at the results.

## Verdict

**Open.** The method is defined and implemented (`poker_claims_lab.spots`:
`signed_report`, `cluster_bootstrap_top_share`, `band_verdict`) and checked
on synthetic equal, concentrated, signed and zero-total cases. No real data
has been analysed. Spot-level concentration, whatever it turns out to be,
says nothing by itself about a player's skill or about what to study (see
STAT-005).

## Open questions

* The result on authorised, anonymised hand histories, with a defensible
  EV estimator.
* How much the answer depends on the baseline policy.
* Whether the share is stable across stakes, formats and years.
