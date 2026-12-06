<!--
+++
schema = 2
id = "STAT-004"
title = "About 20 % of spots generate about 80 % of expected value"
claim = "Approximately 20 % of decision situations (spots) generate approximately 80 % of a player's expected value."
quantifier = "prevalence"
strongest_form = "About 20 % of spots generate about 80 % of a player's expected value, for any player, taxonomy and reference policy."
weaker_forms = [
  "Concentration is a quantity to measure, which depends on the player, the taxonomy and the reference policy; estimation noise alone inflates the apparent top-20 % share.",
]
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
outcome = "not-assessed"
evidence_types = []
maturity = "exploratory"
model_validity = "simulated"
external_validity = "untested"
evidence = [
  "examples/stat004_spot_ev_concentration.py",
  "tests/test_spots.py",
]
references = []
review = "unreviewed"
+++
-->
<!-- BEGIN GENERATED HEADER: edit the front matter above, then run `python -m poker_claims_lab render` -->
<div align="center">

# STAT-004 · About 20 % of spots generate about 80 % of expected value

<img alt="verdict: Not assessed" src="https://img.shields.io/badge/verdict-Not_assessed-8c959f?style=for-the-badge"> <img alt="review: unreviewed" src="https://img.shields.io/badge/review-unreviewed-8c959f?style=for-the-badge">

[← all claims](../README.md#the-corpus) · [how verdicts are reached](../docs/PROTOCOL.md) · [📘 glossary](../docs/GLOSSARY.md) · [🇫🇷 Version française](fr/STAT-004.md)

</div>

> 💬 **Claim under test**
>
> *Approximately 20 % of decision situations (spots) generate approximately 80 % of a player's expected value.*

**Verdict:** ⚪ **Not assessed**. Not assessed yet: tooling, data or review still missing. **Review:** unreviewed, not yet checked by a second contributor.

**Evidence type:** — · **Maturity:** exploratory · **Model validity:** simulated · **External validity:** untested on real data

| 🗂️ **At a glance** | |
| :-- | :-- |
| 🎯 **Scope** | NLHE cash games, by stake, format and population; one player's (or a population's) decisions grouped into a mutually exclusive spot taxonomy. |
| 🔢 **Quantifier** | prevalence — A share, frequency or proportion in a population ('about 80 %'). |
| 💪 **Strongest reasonable form** | About 20 % of spots generate about 80 % of a player's expected value, for any player, taxonomy and reference policy. |
| 🪶 **Weaker forms that survive** | — Concentration is a quantity to measure, which depends on the player, the taxonomy and the reference policy; estimation noise alone inflates the apparent top-20 % share. |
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

## 💡 In one minute

> [!TIP]
> The hypothesis: *about 20 % of decision situations generate about 80 % of
> [expected value](../docs/GLOSSARY.md#expected-value)*. It is a research question, not a measured fact: no
> [80/20](../docs/GLOSSARY.md#pareto) ratio is assumed. Measuring it raises two traps. EV contributions
> can be **negative**, so a "share of the total" can exceed 100 % or be
> undefined. And a share measured on a [sample](../docs/GLOSSARY.md#sample) needs an **interval**: on
> synthetic data, a true share of 64 % comes out as 62 % with an interval
> of 53–73 %, which neither confirms nor refutes "about 80 %". The sheet
> stays **open** until real data is analysed.

## 📖 Words to know

| word | meaning, in plain terms |
| --- | --- |
| **spot** | a type of decision ("button open, 100 bb deep", "big blind facing a river overbet"...) |
| **EV contribution** $c_i$ | how much expected value the player's decisions in spot $i$ add per 100 hands, compared with a stated baseline. It can be **negative** |
| **positive / negative part** | the sum of the positive contributions, and the sum of the losses (as positive numbers), each reported on its own |
| **top-20 % share** | the part of a total carried by the best fifth of the spots |
| **session** | a block of play; decisions in one session are [correlated](../docs/GLOSSARY.md#correlation) (same opponents, same mood) |
| **cluster [bootstrap](../docs/GLOSSARY.md#bootstrap)** | estimating uncertainty by resampling whole sessions, with replacement, many times |
| **[pre-registered](../docs/GLOSSARY.md#pre-registration) band** | the range that counts as "about 80 %", fixed before the data is seen, here 70–90 % |

Not the same question as [STAT-001](STAT-001.md) (profits across
**players**) or [STAT-005](STAT-005.md) (avoidable **loss** across spots
and what to study).

## 🧮 The maths

Split the contributions into their positive and negative parts:

```math
P = \sum_i \max(c_i, 0), \qquad
N = \sum_i \max(-c_i, 0), \qquad
\text{net} = P - N .
```

The top-20 % share is computed **within each part**, with its own
denominator:

```math
\text{share}^{+}_{20\%} = \frac{\text{sum of the largest fifth of the positive } c_i}{P},
\qquad
\text{share}^{-}_{20\%} = \frac{\text{sum of the largest fifth of the losses}}{N}.
```

Both lie between 0 and 1. A share of the **net**, top-fifth sum ÷
$(P - N)$, does not: when losses pull the net down it can exceed 1, and
when $P = N$ it is a division by zero.

**Verdict against the band.** With a 90 % interval $[a, b]$ for the share
and the pre-registered band $[0.70, 0.90]$:

```math
[a, b] \subseteq [0.70, 0.90] \Rightarrow \text{consistent with 80/20},
\qquad
[a, b] \cap [0.70, 0.90] = \varnothing \Rightarrow \text{not 80/20},
\qquad
\text{otherwise inconclusive}.
```

<details>
<summary>🔎 Why resample sessions, not decisions</summary>

If decisions within a session share a random shift $u_s$, their results
are positively correlated. The [variance](../docs/GLOSSARY.md#variance) of a session's total is then
larger than the sum of its decisions' variances (it adds the covariance
terms). Resampling single decisions treats them as [independent](../docs/GLOSSARY.md#independence) and
ignores those terms, so the interval comes out too narrow. Resampling
whole sessions keeps each session's internal correlation, and the
bootstrap distribution of the share then reflects the true sampling
variability. On the synthetic data below, these 90 % intervals contained
the true value in 95 % of 40 seeds. $\blacksquare$

</details>

## 📊 The evidence

**The pipeline:**

```mermaid
flowchart LR
    D["decisions<br/>(one per row)"] --> T["spot taxonomy<br/>each decision → exactly one spot"]
    T --> C["per-spot contribution<br/>rate × EV per occurrence (bb/100)"]
    C --> P["positive part<br/>its own total"]
    C --> N["negative part<br/>its own total"]
    P --> S["top-20 % share<br/>with a cluster bootstrap interval"]
    N --> S2["top-20 % share<br/>of the losses"]
    S --> B{"inside the<br/>pre-registered band?"}
    classDef good fill:#dafbe1,stroke:#1a7f37,color:#0d1117
    classDef bad fill:#ffebe9,stroke:#cf222e,color:#0d1117
    classDef info fill:#ddf4ff,stroke:#0969da,color:#0d1117
    class P,S good
    class N,S2 bad
    class D,T,C info
```

**Why signed EV needs care.** Four synthetic cases of 10 spots ([bb/100](../docs/GLOSSARY.md#winrate)):

| case | contributions | net | positive part: top-20 % | negative part: top-20 % | share of the **net** (not used) |
| --- | --- | ---: | ---: | ---: | ---: |
| A equal | 1 × 10 | +10 | 20 % | none | 20 % |
| B concentrated | 40, 40, 2.5 × 8 | +100 | 80 % | none | 80 % |
| C signed | 5, 3, 2, 0 × 5, −1, −4 | +5 | 80 % | 100 % | ❌ $\color{#cf222e}{\textsf{160}}$ % |
| D zero net | 3, 2, 0 × 6, −2, −3 | 0 | 100 % | 100 % | ❌ $\color{#cf222e}{\textsf{undefined}}$ |

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#0969da"}}}}%%
xychart-beta
    title "Case C: contribution of each spot (bb/100)"
    x-axis ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9", "S10"]
    y-axis "bb/100" -5 --> 6
    bar [5, 3, 2, 0, 0, 0, 0, 0, -1, -4]
```

In case C the top two spots "hold 160 % of the EV" because the negative
spots pull the net total down. Reporting the two parts separately gives
meaningful numbers in every case.

**A synthetic dress rehearsal.** 1,000 sessions of 20 decisions, 10
spots, each session with its own random shift. True top-20 % share: 64 %.

| measurement | top-20 % share | 90 % interval | vs band 70–90 % |
| --- | ---: | --- | --- |
| all sessions, 10 spots | 62 % | 53 %–73 % | ⚠️ $\color{#bf8700}{\textsf{inconclusive}}$ (overlaps) |
| same decisions, 5 coarser spots (true 41 %) | 42 % | 36 %–50 % | ❌ below the band |
| development half of the sessions | 60 % | 50 %–75 % | ⚠️ overlaps |
| [hold-out](../docs/GLOSSARY.md#hold-out) half of the sessions | 62 % | 51 %–76 % | ⚠️ overlaps |

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#0969da, #bf8700, #bf8700"}}}}%%
xychart-beta
    title "Estimated share (blue) and 90 % interval ends (orange), %"
    x-axis ["10 spots", "5 spots", "development", "hold-out"]
    y-axis "top-20 % share (%)" 0 --> 100
    bar [62, 42, 60, 62]
    line [53, 36, 50, 51]
    line [73, 50, 75, 76]
```

* **The interval matters.** 53–73 % overlaps the band 70–90 %: the verdict
  is *inconclusive*, neither "80/20 confirmed" nor "refuted".
* **Granularity matters.** The same decisions grouped into 5 spots
  instead of 10 give 42 % instead of 62 %. The taxonomy must be fixed in
  advance.
* **The independent unit is the session**, and a disjoint split
  (development / hold-out) checks that the result is not an accident of
  one sample.

**Protocol for real data:**

1. Pre-register ([template](../docs/PREREGISTRATION_TEMPLATE.md)) the spot
   taxonomy, the EV estimator and its baseline, the unit (bb/100), the
   band that counts as "about 80 %", the independent unit and the split.
2. Start with offline NLHE cash-game hand histories, by stake, format and
   population (FPDB-3 import, roadmap), documenting rake, sampling and
   selection.
3. For each spot, estimate the occurrence rate and the conditional
   expected contribution, then the contribution in bb/100.
4. Report the net total, both parts, their [concentration curves](../docs/GLOSSARY.md#concentration-curve) and the
   top-20 % share with a cluster bootstrap interval.
5. Check sensitivity to granularity and stakes, and validate on the
   hold-out sample. No threshold is tuned after seeing the results.

### Undefined totals and conditional intervals

A stratum whose total contribution is not positive counts as 0 in the positive
part. When no stratum has a positive contribution, concentration is
**undefined** — neither 0 % nor 100 % — and no share is reported; the same
holds for a single stratum. The bootstrap interval uses only resamples whose
total is positive, reports the excluded fraction, and is withheld when fewer
than 90 % of resamples are defined (a threshold fixed in advance), so any
interval is conditional on the resample carrying positive mass. Ranking strata
by estimated impact also overstates concentration, because the largest noise is
selected into the top; sparse strata are therefore pooled with a
pre-registered threshold before ranking.

## ⚖️ Verdict

> [!NOTE]
> **Open.** The method is defined and implemented
> (`poker_claims_lab.spots`: `signed_report`,
> `cluster_bootstrap_top_share`, `band_verdict`) and checked on synthetic
> equal, concentrated, signed and zero-total cases. No real data has been
> analysed. Spot-level concentration, whatever it turns out to be, says
> nothing by itself about a player's skill or about what to study (see
> [STAT-005](STAT-005.md)).

## ❓ Open questions

* The result on authorised, anonymised hand histories, with a defensible
  EV estimator.
* How much the answer depends on the baseline policy.
* Whether the share is stable across stakes, formats and years.

## 🔁 Reproduce

```bash
python examples/stat004_spot_ev_concentration.py
python -m pytest tests/test_spots.py
```
