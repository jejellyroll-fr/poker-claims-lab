<!--
+++
id = "STAT-005"
title = "The most common spots hold most of the recoverable EV and should be studied first"
claim = "About 20 % of spots account for about 80 % of a player's recoverable EV loss, and the most common spots should be studied first."
status = "open"
review = "unreviewed"
scope = "NLHE cash games; one player's decisions grouped into a mutually exclusive spot taxonomy; EV loss against a stated reference policy."
assumptions = [
  "Spots form a mutually exclusive taxonomy (position, street, pot type, stack depth, action history); each decision belongs to exactly one spot.",
  "EV loss per decision is measured against a stated reference policy (an equilibrium approximation or an opponent model), as a local regret with the rest of the strategy held fixed; upstream and downstream gains are not summed.",
  "Impact = frequency per 100 hands x average loss per occurrence, in bb/100.",
  "Recoverable fraction and study hours are assumptions about learning, not measurements; they are reported separately from the EV estimate.",
  "The counter-example and the toy strata are synthetic numbers chosen for illustration.",
]
method = "Exact arithmetic on a two-spot counter-example (frequency versus impact rank), a priority score under stated learning assumptions, concentration curves on synthetic strata, and a seeded simulation of how estimation noise inflates concentration. Empirical part: planned pre-registered study on hand histories."
evidence = ["examples/stat005_spot_priority.py", "tests/test_spots.py"]
references = []
+++
-->
<!-- BEGIN GENERATED HEADER: edit the front matter above, then run `python -m poker_claims_lab render` -->
<div align="center">

# STAT-005 · The most common spots hold most of the recoverable EV and should be studied first

<img alt="verdict: Open" src="https://img.shields.io/badge/verdict-Open-8c959f?style=for-the-badge"> <img alt="review: unreviewed" src="https://img.shields.io/badge/review-unreviewed-8c959f?style=for-the-badge">

[← all claims](../README.md#the-corpus) · [how verdicts are reached](../docs/PROTOCOL.md)

</div>

> 💬 **Claim under test**
>
> *About 20 % of spots account for about 80 % of a player's recoverable EV loss, and the most common spots should be studied first.*

**Verdict:** ⚪ **Open**. Not assessed yet: tooling or data still missing. **Review:** unreviewed, not yet checked by a second contributor.

| 🗂️ **At a glance** | |
| :-- | :-- |
| 🎯 **Scope** | NLHE cash games; one player's decisions grouped into a mutually exclusive spot taxonomy; EV loss against a stated reference policy. |
| 🧪 **Method** | Exact arithmetic on a two-spot counter-example (frequency versus impact rank), a priority score under stated learning assumptions, concentration curves on synthetic strata, and a seeded simulation of how estimation noise inflates concentration. Empirical part: planned pre-registered study on hand histories. |
| 📂 **Evidence** | [`examples/stat005_spot_priority.py`](../examples/stat005_spot_priority.py) · [`tests/test_spots.py`](../tests/test_spots.py) |
| 📚 **References** | — |

<details>
<summary>📌 <b>Assumptions the verdict depends on</b> (5)</summary>

1. Spots form a mutually exclusive taxonomy (position, street, pot type, stack depth, action history); each decision belongs to exactly one spot.
2. EV loss per decision is measured against a stated reference policy (an equilibrium approximation or an opponent model), as a local regret with the rest of the strategy held fixed; upstream and downstream gains are not summed.
3. Impact = frequency per 100 hands x average loss per occurrence, in bb/100.
4. Recoverable fraction and study hours are assumptions about learning, not measurements; they are reported separately from the EV estimate.
5. The counter-example and the toy strata are synthetic numbers chosen for illustration.

</details>

<!-- END GENERATED HEADER -->

## Claim

The hypothesis tested here has two parts:

1. *About 20 % of spots account for about 80 % of a player's recoverable EV
   loss* (an empirical statement about real players);
2. *the most common spots should therefore be studied first* (a rule for
   choosing what to study).

It is an independently formulated hypothesis, not a quotation or an
assessment of any particular speaker. It is different from
[STAT-001](STAT-001.md), which is about profits concentrated across
**players**, not EV across **spots**.

## In plain words

* A **spot** is a type of decision, for example "big blind facing a button
  open, 100 bb deep".
* The **frequency** of a spot is how often it happens: say 20 times per 100
  hands.
* The **loss per occurrence** is how much EV a player gives up on average
  each time, compared with a reference strategy.
* The **impact** is frequency × loss per occurrence. It is the only one of
  these numbers measured in bb/100, so it is the only one that can be
  compared and added across spots.

```mermaid
flowchart LR
    F["frequency<br/>per 100 hands"] --> I["impact<br/>bb/100"]
    L["loss per<br/>occurrence (bb)"] --> I
    I --> R["recoverable<br/>bb/100"]
    RF["recoverable share<br/>(assumption)"] --> R
    R --> P["priority<br/>bb/100 per study hour"]
    H["study hours<br/>(assumption)"] --> P
    style RF stroke-dasharray: 5 5
    style H stroke-dasharray: 5 5
```

The dashed boxes are **assumptions about learning**. EV data can measure the
impact; it cannot measure how much of it a player will recover by studying.

## Analysis

### 1. Frequency does not rank impact

| spot | frequency per 100 hands | loss per occurrence | impact |
| --- | ---: | ---: | ---: |
| common spot | 20 | 0.1 bb | **2 bb/100** |
| rare spot | 0.5 | 8 bb | **4 bb/100** |

```mermaid
xychart-beta
    title "Frequency (per 100 hands) versus impact (bb/100)"
    x-axis ["common: frequency", "rare: frequency", "common: impact", "rare: impact"]
    y-axis "value" 0 --> 22
    bar [20, 0.5, 2, 4]
```

The common spot happens 40 times more often, yet the rare spot costs twice
as much per 100 hands. Ranking by frequency puts the common spot first;
ranking by impact puts the rare spot first.

### 2. Study priority needs more than impact

A candidate priority score is

> priority = frequency × loss per occurrence × recoverable share ÷ study hours

With the assumptions in the example (80 % of the common spot's loss
recoverable in 2 hours, 50 % of the rare spot's in 10 hours):

| spot | impact | recoverable share | study hours | priority |
| --- | ---: | ---: | ---: | ---: |
| common spot | 2.0 bb/100 | 0.8 | 2 | 0.80 bb/100 per hour |
| rare spot | 4.0 bb/100 | 0.5 | 10 | 0.20 bb/100 per hour |

Now the common spot comes first again. If the rare spot were easier to fix
(90 % in 2 hours), it would come first. Neither "study the common spots
first" nor "study the costly spots first" holds in general: the answer
depends on numbers that must be measured or stated.

### 3. Concentration is measured, not assumed

Ten synthetic strata (total avoidable loss 6.58 bb/100), ranked by impact.
The curve shows the share of the total loss carried by the top share of
strata; the straight line is what equal strata would give.

```mermaid
xychart-beta
    title "Cumulative share of avoidable loss (10 synthetic strata)"
    x-axis "share of strata, ranked by impact" ["0", "0.1", "0.2", "0.3", "0.4", "0.5", "0.6", "0.7", "0.8", "0.9", "1.0"]
    y-axis "share of total loss" 0 --> 1
    line [0, 0.18, 0.32, 0.46, 0.58, 0.70, 0.79, 0.88, 0.94, 0.97, 1.0]
    line [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
```

* The top 20 % of strata carry **32 %** of the loss, not 80 %.
* 80 % of the loss needs the top **61 %** of strata.
* The two **most frequent** strata carry only **21 %** of the loss.
* Grouping the same spots into 5 coarser strata changes the top-20 % share
  to **27 %**: concentration depends on how spots are cut.

These numbers describe the synthetic table, not real players. They show
what must be computed, and why the taxonomy must be fixed before looking
at the data.

### 4. Noise creates concentration

Twenty strata with the **same** true loss have no concentration at all: the
top 20 % carry 20 %. Estimated from few decisions, they look concentrated,
because the strata that happen to be over-estimated rise to the top:

```mermaid
xychart-beta
    title "Apparent top-20 % share of 20 equal strata"
    x-axis "decisions per stratum" ["10", "100", "10,000", "true value"]
    y-axis "share (%)" 0 --> 50
    bar [43, 28, 21, 20]
```

A real study must therefore pre-register how it handles sparse strata (for
example pooling those with too few decisions, `pool_sparse`), zero totals
(no concentration can be computed), and correlated decisions (standard
errors per hand or session, as in [HEUR-001](HEUR-001.md)).

## How the empirical part would be tested

1. Pre-register the spot taxonomy, the reference policy, the loss metric
   and the grouping ([PROTOCOL](../docs/PROTOCOL.md) section 4).
2. On a development sample, estimate frequency and conditional loss per
   spot with intervals; pool sparse spots by the pre-registered rule.
3. On a disjoint hold-out sample, report the concentration curve of
   non-negative loss with intervals, and its sensitivity to the reference
   policy, the population and the grouping.
4. Report impact separately from the assumed recoverable share and study
   cost.
5. A claim about **learning efficiency** ("studying common spots first
   improves results faster") needs a prospective, controlled comparison of
   performance before and after study. Observed losses alone cannot show it.

## Verdict

**Open** for the empirical 80/20 statement: no real data has been analysed.

The inference from frequency to study priority has a **mathematical
counter-example**: a spot seen 20 times per 100 hands at 0.1 bb (2 bb/100)
costs less than a spot seen 0.5 times at 8 bb (4 bb/100). Frequency alone
cannot rank economic impact. Study priority depends on further assumptions
(recoverable share, study time) that can reverse the ranking either way.

This is a statement about arithmetic and measurement, not evidence about
real players or about the effectiveness of any coaching. It does not say
that rare spots are unimportant, or that common spots are; it does not say
that 80/20 holds or fails in general.

## Open questions

* The empirical concentration of avoidable loss by stake and format, on
  anonymised hand histories (FPDB-3 integration, roadmap).
* How sensitive the ranking is to the reference policy.
* A controlled study of learning outcomes.
