<!--
+++
schema = 2
id = "STAT-005"
title = "The most common spots hold most of the recoverable EV and should be studied first"
claim = "About 20 % of spots account for about 80 % of a player's recoverable EV loss, and the most common spots should be studied first."
quantifier = "prevalence"
strongest_form = "About 20 % of spots account for about 80 % of a player's recoverable EV loss, and the most frequent spots should therefore be studied first."
weaker_forms = [
  "Impact equals frequency times loss per occurrence; study priority also depends on the recoverable share and the study time, and frequency alone does not rank impact.",
]
scope = "NLHE cash games; one player's decisions grouped into a mutually exclusive spot taxonomy; EV loss against a stated reference policy."
assumptions = [
  "Spots form a mutually exclusive taxonomy (position, street, pot type, stack depth, action history); each decision belongs to exactly one spot.",
  "EV loss per decision is measured against a stated reference policy (an equilibrium approximation or an opponent model), as a local regret with the rest of the strategy held fixed; upstream and downstream gains are not summed.",
  "Impact = frequency per 100 hands x average loss per occurrence, in bb/100.",
  "Recoverable fraction and study hours are assumptions about learning, not measurements; they are reported separately from the EV estimate.",
  "The counter-example and the toy strata are synthetic numbers chosen for illustration.",
]
method = "Exact arithmetic on a two-spot counter-example (frequency versus impact rank), a priority score under stated learning assumptions, concentration curves on synthetic strata, and a seeded simulation of how estimation noise inflates concentration. Empirical part: planned pre-registered study on hand histories."
outcome = "not-assessed"
evidence_types = []
maturity = "exploratory"
model_validity = "simulated"
external_validity = "untested"
evidence = [
  "examples/stat005_spot_priority.py",
  "tests/test_spots.py",
]
references = []
review = "unreviewed"

[[subclaims]]
id = "STAT-005-a"
statement = "About 20 % of spots account for about 80 % of recoverable EV loss."
quantifier = "prevalence"
outcome = "not-assessed"
evidence_types = []
note = "Needs an authorised, pre-registered hand-history study (issue #27)."

[[subclaims]]
id = "STAT-005-b"
statement = "The most frequent spots should be studied first."
quantifier = "universal"
outcome = "contradicted"
evidence_types = ["counterexample", "proof"]
note = "Impact depends on loss per occurrence as well as frequency."
+++
-->
<!-- BEGIN GENERATED HEADER: edit the front matter above, then run `python -m poker_claims_lab render` -->
<div align="center">

# STAT-005 · The most common spots hold most of the recoverable EV and should be studied first

<img alt="verdict: Not assessed" src="https://img.shields.io/badge/verdict-Not_assessed-8c959f?style=for-the-badge"> <img alt="review: unreviewed" src="https://img.shields.io/badge/review-unreviewed-8c959f?style=for-the-badge">

[← all claims](../README.md#the-corpus) · [how verdicts are reached](../docs/PROTOCOL.md) · [📘 glossary](../docs/GLOSSARY.md) · [🇫🇷 Version française](fr/STAT-005.md)

</div>

> 💬 **Claim under test**
>
> *About 20 % of spots account for about 80 % of a player's recoverable EV loss, and the most common spots should be studied first.*

**Verdict:** ⚪ **Not assessed**. Not assessed yet: tooling, data or review still missing. **Review:** unreviewed, not yet checked by a second contributor.

**Evidence type:** — · **Maturity:** exploratory · **Model validity:** simulated · **External validity:** untested on real data

| 🗂️ **At a glance** | |
| :-- | :-- |
| 🎯 **Scope** | NLHE cash games; one player's decisions grouped into a mutually exclusive spot taxonomy; EV loss against a stated reference policy. |
| 🔢 **Quantifier** | prevalence — A share, frequency or proportion in a population ('about 80 %'). |
| 💪 **Strongest reasonable form** | About 20 % of spots account for about 80 % of a player's recoverable EV loss, and the most frequent spots should therefore be studied first. |
| 🪶 **Weaker forms that survive** | — Impact equals frequency times loss per occurrence; study priority also depends on the recoverable share and the study time, and frequency alone does not rank impact. |
| 🧪 **Method** | Exact arithmetic on a two-spot counter-example (frequency versus impact rank), a priority score under stated learning assumptions, concentration curves on synthetic strata, and a seeded simulation of how estimation noise inflates concentration. Empirical part: planned pre-registered study on hand histories. |
| 📂 **Evidence** | [`examples/stat005_spot_priority.py`](../examples/stat005_spot_priority.py) · [`tests/test_spots.py`](../tests/test_spots.py) |
| 📚 **References** | — |

#### 🧩 Sub-hypotheses

| sub-hypothesis | Quantifier | Verdict | Evidence type |
| :-- | :-- | :-- | :-- |
| **STAT-005-a** About 20 % of spots account for about 80 % of recoverable EV loss. | prevalence | ⚪ Not assessed | — |
| **STAT-005-b** The most frequent spots should be studied first. | universal | 🔴 Contradicted | counter-example · proof |

<details>
<summary>📌 <b>Assumptions the verdict depends on</b> (5)</summary>

1. Spots form a mutually exclusive taxonomy (position, street, pot type, stack depth, action history); each decision belongs to exactly one spot.
2. EV loss per decision is measured against a stated reference policy (an equilibrium approximation or an opponent model), as a local regret with the rest of the strategy held fixed; upstream and downstream gains are not summed.
3. Impact = frequency per 100 hands x average loss per occurrence, in bb/100.
4. Recoverable fraction and study hours are assumptions about learning, not measurements; they are reported separately from the EV estimate.
5. The counter-example and the toy strata are synthetic numbers chosen for illustration.

</details>

<!-- END GENERATED HEADER -->

## 💡 In one minute

> [!TIP]
> The hypothesis has two parts: *about 20 % of spots account for about
> 80 % of a player's recoverable [EV](../docs/GLOSSARY.md#expected-value) loss* (a statement about real players),
> and *the most common spots should therefore be studied first* (a rule for
> choosing what to study). The second part fails on arithmetic alone: a
> spot seen **40 times more often** can cost **half as much**. And "what to
> study first" also depends on how much of a loss can be recovered and how
> long that takes, which EV data cannot measure. The empirical [80/20](../docs/GLOSSARY.md#pareto) part
> stays **open**: no real data yet. Not to be confused with
> [STAT-001](STAT-001.md), which is about profits across **players**.

## 📖 Words to know

| word | meaning, in plain terms |
| --- | --- |
| **spot** | a type of decision, e.g. "big blind facing a button open, 100 bb deep" |
| **frequency** $f$ | how often the spot happens, per 100 hands |
| **loss per occurrence** $\ell$ | the EV given up on average each time, in bb, compared with a reference strategy |
| **impact** | frequency × loss per occurrence, in [bb/100](../docs/GLOSSARY.md#winrate): the only one of these numbers that can be compared and added across spots |
| **recoverable share** $r$ | the part of the loss a player would actually fix by studying (an assumption) |
| **study hours** $h$ | the time needed to fix it (an assumption) |
| **stratum** | a group of spots treated as one in the analysis (plural: strata) |
| [**concentration curve**](../docs/GLOSSARY.md#concentration-curve) | the share of the total loss carried by the top x % of strata, ranked by impact |

## 🧮 The maths

For each spot $i$:

```math
\underbrace{\text{impact}_i = f_i \cdot \ell_i}_{\text{bb/100}}
\qquad\qquad
\underbrace{\text{priority}_i = \frac{f_i \cdot \ell_i \cdot r_i}{h_i}}_{\text{bb/100 recovered per study hour}}
```

Ranking by $f_i$ alone agrees with ranking by impact only if $\ell_i$ does
not vary, and with ranking by priority only if $\ell_i r_i / h_i$ does not
vary. Neither is true in general.

**Concentration.** Rank the $n$ strata by impact, $I_{(1)} \ge I_{(2)} \ge \dots$
The share carried by the top fraction $x$ is

```math
C(x) = \frac{\sum_{k \le xn} I_{(k)}}{\sum_{k \le n} I_{(k)}},
\qquad C(x) = x \text{ when all strata are equal.}
```

"80/20" is the statement $C(0.2) \approx 0.8$. $C$ depends on how the spots
are grouped into strata, so the grouping must be fixed before the data is
seen.

<details>
<summary>🔎 Why noise inflates concentration</summary>

Take $n$ strata with the **same** true impact $\mu$, so $C(0.2) = 0.2$
exactly. Each is estimated with [independent](../docs/GLOSSARY.md#independence) noise:
$\hat I_k = \mu + \varepsilon_k$, with mean-zero errors. Ranking by $\hat I$
puts at the top the strata whose $\varepsilon$ happened to be largest, so
the average of the top fifth of the $\hat I$ is **above** $\mu$, while the
overall average stays $\mu$. The apparent $C(0.2)$ is therefore above 0.2,
and the gap grows with the size of the errors, i.e. with fewer decisions
per stratum. It disappears only as the errors shrink. $\blacksquare$

</details>

## 📊 The evidence

```mermaid
flowchart LR
    F["frequency<br/>per 100 hands"] --> I["impact<br/>bb/100"]
    L["loss per<br/>occurrence (bb)"] --> I
    I --> R["recoverable<br/>bb/100"]
    RF["recoverable share<br/>(assumption)"] --> R
    R --> P["priority<br/>bb/100 per study hour"]
    H["study hours<br/>(assumption)"] --> P
    classDef info fill:#ddf4ff,stroke:#0969da,color:#0d1117
    classDef warn fill:#fff8c5,stroke:#bf8700,color:#0d1117,stroke-dasharray: 5 5
    class F,L,I,R,P info
    class RF,H warn
```

The dashed yellow boxes are **assumptions about learning**: EV data can
measure impact, not how much of it studying recovers.

### 1. Frequency does not rank impact

| spot | frequency per 100 hands | loss per occurrence | impact |
| --- | ---: | ---: | ---: |
| common spot | **20** | 0.1 bb | $\color{#1a7f37}{\textsf{2 bb/100}}$ |
| rare spot | 0.5 | **8 bb** | $\color{#cf222e}{\textsf{4 bb/100}}$ |

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#0969da"}}}}%%
xychart-beta
    title "Frequency (per 100 hands) versus impact (bb/100)"
    x-axis ["common: frequency", "rare: frequency", "common: impact", "rare: impact"]
    y-axis "value" 0 --> 22
    bar [20, 0.5, 2, 4]
```

The common spot happens 40 times more often, yet the rare spot costs twice
as much per 100 hands.

### 2. Study priority needs more than impact

With the example's assumptions (80 % of the common spot's loss
recoverable in 2 hours, 50 % of the rare spot's in 10 hours):

| spot | impact | recoverable share | study hours | priority |
| --- | ---: | ---: | ---: | ---: |
| common spot | 2.0 bb/100 | 0.8 | 2 | ✅ $\color{#1a7f37}{\textsf{0.80}}$ bb/100 per hour |
| rare spot | 4.0 bb/100 | 0.5 | 10 | $\color{#8c959f}{\textsf{0.20}}$ bb/100 per hour |

Now the common spot comes first again. If the rare spot were easier to fix
(90 % in 2 hours), it would come first. Neither "study the common spots
first" nor "study the costly spots first" holds in general.

### 3. Concentration is measured, not assumed

Ten synthetic strata (total avoidable loss 6.58 bb/100), ranked by impact.
Blue: the concentration curve. Grey: equal strata.

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#0969da, #8c959f"}}}}%%
xychart-beta
    title "Cumulative share of avoidable loss (10 synthetic strata)"
    x-axis "share of strata, ranked by impact" ["0", "0.1", "0.2", "0.3", "0.4", "0.5", "0.6", "0.7", "0.8", "0.9", "1.0"]
    y-axis "share of total loss" 0 --> 1
    line [0, 0.18, 0.32, 0.46, 0.58, 0.70, 0.79, 0.88, 0.94, 0.97, 1.0]
    line [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
```

| question | answer on the synthetic table | 80/20 would say |
| --- | --- | --- |
| share carried by the top 20 % of strata | **32 %** | 80 % |
| strata needed for 80 % of the loss | top **61 %** | 20 % |
| share carried by the 2 most frequent strata | **21 %** | — |
| top-20 % share with 5 coarser strata | **27 %** | — |

These numbers describe the synthetic table, not real players. They show
what must be computed, and why the grouping must be fixed in advance.

### 4. Noise creates concentration

Twenty strata with the **same** true loss (true top-20 % share: 20 %),
estimated from few or many decisions:

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#cf222e"}}}}%%
xychart-beta
    title "Apparent top-20 % share of 20 equal strata (%)"
    x-axis "decisions per stratum" ["10", "100", "10,000", "true value"]
    y-axis "share (%)" 0 --> 50
    bar [43, 28, 21, 20]
```

A real study must [pre-register](../docs/GLOSSARY.md#pre-registration) how it handles sparse strata (for example
pooling those with too few decisions, `pool_sparse`), zero totals (no
concentration can be computed) and [correlated](../docs/GLOSSARY.md#correlation) decisions ([standard errors](../docs/GLOSSARY.md#standard-error)
per hand or session, as in [HEUR-001](HEUR-001.md)).

### How the empirical part would be tested

1. Pre-register the spot taxonomy, the reference policy, the loss metric
   and the grouping ([PROTOCOL](../docs/PROTOCOL.md) section 4).
2. On a development [sample](../docs/GLOSSARY.md#sample), estimate frequency and conditional loss per
   spot with intervals; pool sparse spots by the pre-registered rule.
3. On a disjoint [hold-out](../docs/GLOSSARY.md#hold-out) sample, report the concentration curve of
   non-negative loss with intervals, and its sensitivity to the reference
   policy, the population and the grouping.
4. Report impact separately from the assumed recoverable share and study
   cost.
5. A claim about **learning efficiency** ("studying common spots first
   improves results faster") needs a prospective, controlled comparison
   of performance before and after study. Observed losses alone cannot
   show it.

### Undefined totals

Concentration is undefined, not zero and not one, when no spot has a positive
contribution; an interval is reported only when at least 90 % of the cluster
resamples are defined, and it is then conditional on that. Ranking by
frequency is unaffected: it stays a ranking by *f*, not by impact.

## ⚖️ Verdict

> [!NOTE]
> **Open** for the empirical 80/20 statement: no real data has been
> analysed. The inference from frequency to study priority has a
> **mathematical counter-example**: a spot seen 20 times per 100 hands at
> 0.1 bb (2 bb/100) costs less than a spot seen 0.5 times at 8 bb
> (4 bb/100). Study priority further depends on assumptions (recoverable
> share, study time) that can reverse the ranking either way. This is a
> statement about arithmetic and measurement, not about real players or
> about any way of studying.

## ❓ Open questions

* The empirical concentration of avoidable loss by stake and format, on
  anonymised hand histories (FPDB-3 integration, roadmap).
* How sensitive the ranking is to the reference policy.
* A controlled study of learning outcomes.

## 🔁 Reproduce

```bash
python examples/stat005_spot_priority.py
python -m pytest tests/test_spots.py
```
