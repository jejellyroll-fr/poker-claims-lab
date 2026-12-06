<!--
+++
schema = 2
id = "HEUR-001"
title = "Heuristics generalise across spots"
claim = "A heuristic that works in the spots where it was designed (e.g. 'c-bet small on dry boards') works about as well in other spots."
quantifier = "methodological"
strongest_form = "A poker heuristic that performs well on the spots it was designed for generalises to unseen spots within a pre-registered economic margin."
weaker_forms = []
scope = "Postflop heuristics in NLHE, judged by EV loss per decision against a stated baseline policy."
assumptions = [
  "A heuristic is a rule mapping observable features (board, position, stacks) to an action or frequency.",
  "Its quality is its EV loss per decision against a pre-registered baseline policy (an equilibrium approximation or an exploitative reference), in bb per decision.",
  "'Works about as well' means: the hold-out loss exceeds the development loss by less than a pre-registered margin delta, AND the hold-out loss stays below a pre-registered absolute ceiling.",
  "Development and hold-out spots are disjoint and split by a variable the heuristic does not use; nothing from the hold-out set is used to design the heuristic.",
  "Confidence bounds use the normal approximation, at the level of the independent unit (decision, hand or board cluster), with a Bonferroni correction when several heuristics or subgroups are tested.",
]
method = "Pre-registered non-inferiority test of the degradation (hold-out minus development loss) against a margin delta, plus an absolute-loss ceiling; outcome classes supported within margin / fails / inconclusive. Illustrated on seeded synthetic losses; to be run on solved spots."
outcome = "not-assessed"
evidence_types = []
maturity = "exploratory"
model_validity = "approximate"
external_validity = "untested"
evidence = [
  "examples/heur001_noninferiority.py",
  "tests/test_noninferiority.py",
]
references = []
review = "unreviewed"
+++
-->
<!-- BEGIN GENERATED HEADER: edit the front matter above, then run `python -m poker_claims_lab render` -->
<div align="center">

# HEUR-001 · Heuristics generalise across spots

<img alt="verdict: Not assessed" src="https://img.shields.io/badge/verdict-Not_assessed-8c959f?style=for-the-badge"> <img alt="review: unreviewed" src="https://img.shields.io/badge/review-unreviewed-8c959f?style=for-the-badge">

[← all claims](../README.md#the-corpus) · [how verdicts are reached](../docs/PROTOCOL.md) · [📘 glossary](../docs/GLOSSARY.md) · [🇫🇷 Version française](fr/HEUR-001.md)

</div>

> 💬 **Claim under test**
>
> *A heuristic that works in the spots where it was designed (e.g. 'c-bet small on dry boards') works about as well in other spots.*

**Verdict:** ⚪ **Not assessed**. Not assessed yet: tooling, data or review still missing. **Review:** unreviewed, not yet checked by a second contributor.

**Evidence type:** — · **Maturity:** exploratory · **Model validity:** approximate · **External validity:** untested on real data

| 🗂️ **At a glance** | |
| :-- | :-- |
| 🎯 **Scope** | Postflop heuristics in NLHE, judged by EV loss per decision against a stated baseline policy. |
| 🔢 **Quantifier** | methodological — A statement about how to study or measure, not about the game. |
| 💪 **Strongest reasonable form** | A poker heuristic that performs well on the spots it was designed for generalises to unseen spots within a pre-registered economic margin. |
| 🪶 **Weaker forms that survive** | — |
| 🧪 **Method** | Pre-registered non-inferiority test of the degradation (hold-out minus development loss) against a margin delta, plus an absolute-loss ceiling; outcome classes supported within margin / fails / inconclusive. Illustrated on seeded synthetic losses; to be run on solved spots. |
| 📂 **Evidence** | [`examples/heur001_noninferiority.py`](../examples/heur001_noninferiority.py) · [`tests/test_noninferiority.py`](../tests/test_noninferiority.py) |
| 📚 **References** | — |

<details>
<summary>📌 <b>Assumptions the verdict depends on</b> (5)</summary>

1. A heuristic is a rule mapping observable features (board, position, stacks) to an action or frequency.
2. Its quality is its EV loss per decision against a pre-registered baseline policy (an equilibrium approximation or an exploitative reference), in bb per decision.
3. 'Works about as well' means: the hold-out loss exceeds the development loss by less than a pre-registered margin delta, AND the hold-out loss stays below a pre-registered absolute ceiling.
4. Development and hold-out spots are disjoint and split by a variable the heuristic does not use; nothing from the hold-out set is used to design the heuristic.
5. Confidence bounds use the normal approximation, at the level of the independent unit (decision, hand or board cluster), with a Bonferroni correction when several heuristics or subgroups are tested.

</details>

<!-- END GENERATED HEADER -->

## 💡 In one minute

> [!TIP]
> The hypothesis: *a simple rule that works on the spots used to design it
> works about as well on new spots*. For example "on dry boards, c-bet
> small at high frequency", designed from a [sample](../docs/GLOSSARY.md#sample) of solved spots and
> then applied everywhere. Testing it properly needs more than "the
> difference is not significant", which a small study almost always
> finds. This sheet defines the test (a [**non-inferiority**](../docs/GLOSSARY.md#non-inferiority) test with a
> margin fixed in advance), shows on synthetic data what each outcome
> looks like, and stays **open** until a real rule is tested.

## 📖 Words to know

| word | meaning, in plain terms |
| --- | --- |
| **heuristic** | a simple rule of thumb that replaces a full solution |
| **[EV](../docs/GLOSSARY.md#expected-value) loss** | how many big blinds per decision the rule gives up compared with a reference strategy (the **baseline**) |
| **development set** | the spots used to build the rule |
| **[hold-out](../docs/GLOSSARY.md#hold-out) set** | separate spots the rule has never seen, used once, for the test |
| **degradation** $D$ | how much more the rule loses on the hold-out set than on the development set |
| **margin** $\delta$ | the largest degradation that would not matter in practice, fixed **before** looking at the data |
| **ceiling** | the largest acceptable loss on new spots, also fixed in advance |
| [**confidence bound**](../docs/GLOSSARY.md#confidence-interval) | the highest (or lowest) value of $D$ still compatible with the data, at a chosen confidence level |
| **cluster** | a group of decisions that are not [independent](../docs/GLOSSARY.md#independence) (same board, same hand) |
| [**power**](../docs/GLOSSARY.md#power) | the chance that a study concludes *supported* when the rule really generalises |

## 🧮 The maths

Mean losses $\bar L_{\text{dev}}$ and $\bar L_{\text{hold}}$, with standard
errors $SE_{\text{dev}}$ and $SE_{\text{hold}}$ (computed per
cluster when decisions share a board or a hand):

```math
\hat D = \bar L_{\text{hold}} - \bar L_{\text{dev}},
\qquad
\text{SE}(\hat D) = \sqrt{SE_{\text{dev}}^2 + SE_{\text{hold}}^2},
\qquad
U = \hat D + z_{1-\alpha}\,\text{SE}(\hat D).
```

$U$ is the one-sided upper confidence bound: with $\alpha = 0.05$,
$z_{0.95} \approx 1.645$. The decision rule:

```math
\text{supported within margin} \iff
U \lt \delta
\;\text{ and }\;
\bar L_{\text{hold}} + z_{1-\alpha}\,SE_{\text{hold}} \lt \text{ceiling}.
```

If the **lower** bound of $D$ is above $\delta$, or that of the hold-out
loss above the ceiling, the rule **fails**; anything else is
**inconclusive**. With $k$ rules or subgroups tested, use $\alpha / k$
([Bonferroni](../docs/GLOSSARY.md#multiple-comparisons)).

**Power** with $n$ independent decisions per set, spread $s$ and a true
degradation $D$:

```math
\text{power} = \Phi\!\left(\frac{\delta - D}{s\sqrt{2/n}} - z_{1-\alpha}\right).
```

<details>
<summary>🔎 Why "not significantly worse" is the wrong test</summary>

The old criterion said the rule generalises when the lower bound
$\hat D - z_{1-\alpha}\text{SE}$ is at most 0, i.e. when the data cannot
show a degradation. Its outcome depends on $\text{SE}$, i.e. on the sample
size, more than on $D$:

* when $n$ is small, $\text{SE}$ is large, the lower bound is below 0 for
  almost any $D$: everything "generalises";
* when $n$ is large, $\text{SE} \to 0$, and any $D \gt 0$, however tiny,
  makes the lower bound positive: everything "fails".

The non-inferiority rule instead asks whether $D$ is shown to be **below a
margin that matters**. A wide interval cannot pass, a precise interval
with a negligible $D$ can.

**Power formula.** With equal $n$ and spread $s$ per set,
$\text{SE}(\hat D) = s\sqrt{2/n}$. $\hat D$ is [approximately normal](../docs/GLOSSARY.md#normal-distribution) with mean
$D$, so $\Pr[U \lt \delta] = \Pr\bigl[\hat D \lt \delta - z_{1-\alpha}\text{SE}\bigr]
= \Phi\bigl((\delta - D)/\text{SE} - z_{1-\alpha}\bigr)$. $\blacksquare$

</details>

**Which design, and how the bound is computed.** Choose the design before
seeing data: *independent* (one unrelated decision per unit), *clustered*
(decisions sharing a board, hand, session or player are summed per cluster, and
the number of clusters, not of decisions, drives the bound) or *paired* (each
hold-out decision matched to its development counterpart; analyse the per-pair
difference, never the two marginal [standard errors](../docs/GLOSSARY.md#standard-error)). With $G$ clusters the
bound uses a Student-t critical value with $G - 1$ degrees of freedom, and $G$
is reported. Below 10 clusters or 30 decisions the outcome is *inconclusive*
unless a lower floor was pre-registered. $\alpha$ is divided by the number of
comparisons (Bonferroni), and the power calculation is inflated by the design
effect $1 + (m - 1)\rho$ for clusters of $m$ decisions with intra-cluster
[correlation](../docs/GLOSSARY.md#correlation) $\rho$. Multiway clustering (board and player) is not implemented:
use the coarser single factor and say so.

## 📊 The evidence

**The protocol** (full checklist in
[docs/PREREGISTRATION_TEMPLATE.md](../docs/PREREGISTRATION_TEMPLATE.md)):

```mermaid
flowchart TD
    P["1. Pre-register<br/>heuristic, features, baseline, metric,<br/>margin δ, ceiling, α, split, clusters"] --> S["2. Split spots by a variable<br/>the heuristic does not use"]
    S --> D["3. Development set<br/>design / tune the rule"]
    S --> H["4. Hold-out set<br/>used once, for the test"]
    D --> L["5. Mean EV loss per decision<br/>on each set, with standard errors"]
    H --> L
    L --> T{"6. Upper bound of the<br/>degradation below δ?"}
    T -- "yes" --> C{"7. Upper bound of the<br/>hold-out loss below the ceiling?"}
    T -- "lower bound above δ" --> F["❌ fails"]
    T -- "interval touches δ" --> I["⚠️ inconclusive"]
    C -- yes --> OK["✅ supported within margin"]
    C -- "lower bound above ceiling" --> F
    C -- "interval touches ceiling" --> I
    classDef good fill:#dafbe1,stroke:#1a7f37,color:#0d1117
    classDef bad fill:#ffebe9,stroke:#cf222e,color:#0d1117
    classDef warn fill:#fff8c5,stroke:#bf8700,color:#0d1117
    class OK good
    class F bad
    class I warn
```

**Toy example.** Synthetic, seeded losses
(`examples/heur001_noninferiority.py`), spread 0.25 bb per decision,
margin $\delta = 0.05$, ceiling 0.30, one-sided $\alpha = 0.05$:

| scenario | decisions per set | degradation [90 % CI] | hold-out loss | verdict | old criterion |
| --- | ---: | --- | ---: | --- | --- |
| 1 well powered, small degradation | 4,000 | +0.012 [+0.003, +0.021] | 0.112 | ✅ $\color{#1a7f37}{\textsf{supported within margin}}$ | ❌ does not generalise |
| 2 underpowered | 30 | +0.091 [−0.027, +0.209] | 0.197 | ⚠️ $\color{#bf8700}{\textsf{inconclusive}}$ | ✅ generalises |
| 3 clearly worse on new spots | 4,000 | +0.153 [+0.144, +0.162] | 0.251 | ❌ $\color{#cf222e}{\textsf{fails (above the margin)}}$ | ❌ does not generalise |
| 4 equally bad on both sets | 4,000 | −0.000 [−0.009, +0.009] | 0.598 | ❌ $\color{#cf222e}{\textsf{fails (above the ceiling)}}$ | ✅ generalises |
| 5a 40 boards, boards ignored | 4,000 | +0.001 [−0.011, +0.013] | 0.152 | ✅ supported within margin | ✅ generalises |
| 5b 40 boards, board clusters | 4,000 | +0.001 [−0.082, +0.083] | 0.152 | ⚠️ $\color{#bf8700}{\textsf{inconclusive}}$ | ✅ generalises |

The same 90 % intervals, drawn against the margin (• is the estimate):

```text
                    -0.10               0      δ=0.05     0.10      0.15      0.20      0.25
                    |                   |         |         |         |         |         |
1 supported         |                   |[•=]     |         |         |         |         |
2 inconclusive      |              [======================•======================]        |
3 fails (above δ)   |                   |         |         |        [=•]       |         |
5a boards ignored   |                 [=•==]      |         |         |         |         |
5b board clusters   |   [===============•===============]   |         |         |         |
```

* Scenario 2 is the trap of the old criterion: the interval is compatible
  with no degradation **and** with a degradation four times the margin.
* Scenario 4 shows why the ceiling is needed: no degradation, but a bad
  rule.
* Scenarios 5a and 5b use the **same data**. 4,000 decisions come from only
  40 boards, and decisions on the same board share a board effect.
  Treating them as independent makes the interval about 7 times too narrow
  and wrongly gives *supported*.

**How many decisions?** Power with spread 0.25 and no true degradation
(independent decisions):

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#0969da"}}}}%%
xychart-beta
    title "Chance of concluding 'supported' when the rule truly generalises"
    x-axis "decisions per set" ["30", "100", "310", "1000"]
    y-axis "power (%)" 0 --> 100
    bar [19, 41, 80, 100]
```

## ⚖️ Verdict

> [!NOTE]
> **Open.** The protocol is defined and implemented
> (`poker_claims_lab.noninferiority`), and the toy example shows each
> outcome. No real heuristic has been tested yet: that needs solved spots
> as a baseline (poker-eval [CFR](../docs/GLOSSARY.md#regret) solver), a [pre-registered](../docs/GLOSSARY.md#pre-registration) study and a
> hold-out set.

## ❓ Open questions

* Which baseline: a solver [equilibrium](../docs/GLOSSARY.md#nash-equilibrium) (is the heuristic a good
  *approximation*?) or a [best response](../docs/GLOSSARY.md#best-response) to a population (is it
  *profitable*)? The two can disagree (see [GTO-001](GTO-001.md),
  [GTO-002](GTO-002.md)).
* Which margin is economically meaningful for a given format and stake?
* Paired designs: evaluating the heuristic and the baseline on the same
  spots removes spot-to-spot noise from the loss itself.

## 🔁 Reproduce

```bash
python examples/heur001_noninferiority.py
python -m pytest tests/test_noninferiority.py
```
