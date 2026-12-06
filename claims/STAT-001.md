<!--
+++
schema = 2
id = "STAT-001"
title = "Pareto concentration of profits shows skill"
claim = "About 20 % of players earn about 80 % of poker profits, and this concentration reflects skill."
quantifier = "prevalence"
strongest_form = "Profits are concentrated — about 20 % of players hold about 80 % of them — and that concentration is evidence of skill differences."
weaker_forms = [
  "Concentration of profits appears without any skill when per-hand variance or sample size differs across players; concentration alone cannot identify skill.",
]
scope = "Populations of online cash-game players."
assumptions = [
  "Per-player totals are approximately normal (central limit theorem), sd 100 bb/100.",
  "Simulated players are independent; rake is ignored.",
]
method = "Simulate zero-skill populations to get the null distribution; planned: measure concentration and persistence in real data."
outcome = "not-assessed"
evidence_types = []
maturity = "exploratory"
model_validity = "simulated"
external_validity = "untested"
evidence = [
  "examples/zero_skill_pareto.py",
  "tests/test_models.py",
  "tests/test_sheet_maths.py",
]
references = [
  "vanloon2015",
]
review = "unreviewed"
+++
-->
<!-- BEGIN GENERATED HEADER: edit the front matter above, then run `python -m poker_claims_lab render` -->
<div align="center">

# STAT-001 · Pareto concentration of profits shows skill

<img alt="verdict: Not assessed" src="https://img.shields.io/badge/verdict-Not_assessed-8c959f?style=for-the-badge"> <img alt="review: unreviewed" src="https://img.shields.io/badge/review-unreviewed-8c959f?style=for-the-badge">

[← all claims](../README.md#the-corpus) · [how verdicts are reached](../docs/PROTOCOL.md) · [📘 glossary](../docs/GLOSSARY.md) · [🇫🇷 Version française](fr/STAT-001.md)

</div>

> 💬 **Claim under test**
>
> *About 20 % of players earn about 80 % of poker profits, and this concentration reflects skill.*

**Verdict:** ⚪ **Not assessed**. Not assessed yet: tooling, data or review still missing. **Review:** unreviewed, not yet checked by a second contributor.

**Evidence type:** — · **Maturity:** exploratory · **Model validity:** simulated · **External validity:** untested on real data

| 🗂️ **At a glance** | |
| :-- | :-- |
| 🎯 **Scope** | Populations of online cash-game players. |
| 🔢 **Quantifier** | prevalence — A share, frequency or proportion in a population ('about 80 %'). |
| 💪 **Strongest reasonable form** | Profits are concentrated — about 20 % of players hold about 80 % of them — and that concentration is evidence of skill differences. |
| 🪶 **Weaker forms that survive** | — Concentration of profits appears without any skill when per-hand variance or sample size differs across players; concentration alone cannot identify skill. |
| 🧪 **Method** | Simulate zero-skill populations to get the null distribution; planned: measure concentration and persistence in real data. |
| 📂 **Evidence** | [`examples/zero_skill_pareto.py`](../examples/zero_skill_pareto.py) · [`tests/test_models.py`](../tests/test_models.py) · [`tests/test_sheet_maths.py`](../tests/test_sheet_maths.py) |
| 📚 **References** | [Potter van Loon et al. (2015)](https://doi.org/10.1371/journal.pone.0115479) |

<details>
<summary>📌 <b>Assumptions the verdict depends on</b> (2)</summary>

1. Per-player totals are approximately normal (central limit theorem), sd 100 bb/100.
2. Simulated players are independent; rake is ignored.

</details>

<!-- END GENERATED HEADER -->

## 💡 In one minute

> [!TIP]
> "20 % of players take 80 % of the profits, so they must be better." In
> a simulated population where **nobody has any skill**, the top 20 % still
> take about **70 %** of all profits. This is not a quirk of the
> simulation: for pure luck, a short formula gives
> $e^{-z^2/2} \approx 0.70$. Concentration is what luck produces. The
> sign of skill is **persistence**: the same players winning again in a
> new period.

## 📖 Words to know

| word | meaning, in plain terms |
| --- | --- |
| **[80/20](../docs/GLOSSARY.md#pareto) rule** (Pareto) | the idea that a small share of people collect most of a total |
| **profits** | here, the sum of the results of all players who finished ahead; losers' results are not counted |
| **zero skill** | every player's true winrate is exactly 0: results differ only by luck |
| [**bb/100**](../docs/GLOSSARY.md#winrate) | big blinds won per 100 hands, the usual winrate unit |
| [**standard deviation**](../docs/GLOSSARY.md#standard-deviation) (sd) | the typical size of a result's random swing; about 100 bb/100 in no-limit hold'em |
| [**persistence**](../docs/GLOSSARY.md#persistence) | the correlation between the same players' results in two separate periods. 0 = no link, 1 = identical ranking |
| [**correlation**](../docs/GLOSSARY.md#correlation) $r$ | a number from −1 to 1 measuring how two lists move together |

## 🧮 The maths

**Concentration under pure luck.** With zero skill, a player's result after
many hands is [approximately normal](../docs/GLOSSARY.md#normal-distribution) with mean 0 and some spread $\sigma$
(the same for everyone). Let $z_{0.8} \approx 0.8416$ be the point above
which the top 20 % of a standard normal lies. The top 20 % then take this
share of all profits:

```math
\text{share}_{20\%} = \frac{\mathbb E[X \,;\, X \gt z_{0.8}\,\sigma]}{\mathbb E[X \,;\, X \gt 0]}
= \frac{\varphi(z_{0.8})}{\varphi(0)} = e^{-z_{0.8}^2/2} \approx 0.702 .
```

$\sigma$ cancels out: the 70 % does not depend on the number of hands, the
stakes or the [variance](../docs/GLOSSARY.md#variance). **Any** zero-skill population shows it.

**Persistence.** If a player's observed winrate is their true winrate plus
[independent](../docs/GLOSSARY.md#independence) noise, the correlation between two periods is

```math
r = \frac{\mathrm{Var}(\text{true winrates})}{\mathrm{Var}(\text{true winrates}) + \mathrm{Var}(\text{noise})}.
```

With zero skill the numerator is 0, so $r = 0$. With 10 % of players at
+5 bb/100 and the rest at 0: true-winrate variance $0.1 \times 0.9 \times 5^2 = 2.25$,
noise variance over 50 000 hands $100^2 / 500 = 20$, so $r \approx 0.10$.

<details>
<summary>🔎 Proof of the concentration formula</summary>

For $X \sim \mathcal N(0, \sigma^2)$ with density $\frac{1}{\sigma}\varphi(x/\sigma)$,
and any $a \ge 0$:

```math
\mathbb E[X \,;\, X > a] = \int_a^\infty x \,\tfrac{1}{\sigma}\varphi(x/\sigma)\,dx
= \sigma \int_{a/\sigma}^\infty t\,\varphi(t)\,dt = \sigma\,\varphi(a/\sigma),
```

because $\varphi'(t) = -t \varphi(t)$. Taking $a = z_{0.8}\sigma$ for the top
20 % and $a = 0$ for all winners, the ratio is
$\varphi(z_{0.8})/\varphi(0) = e^{-z_{0.8}^2/2}$. $\blacksquare$

**Persistence.** Write period results as $T + N_1$ and $T + N_2$, with
true winrate $T$ and independent noises of variance $\sigma_N^2$. Then
$\mathrm{Cov} = \mathrm{Var}(T)$ and each variance is
$\mathrm{Var}(T) + \sigma_N^2$, which gives the formula. $\blacksquare$

</details>

## 📊 The evidence

Simulation: 10 000 players, 50 000 hands each, sd 100 bb/100, two
independent periods.

| population | top 20 % share of profits | persistence $r$ | formula |
| --- | --- | --- | --- |
| nobody has an edge | ⚠️ **70 %** | $\color{#8c959f}{\textsf{-0.010}}$ | 70.2 %, $r = 0$ |
| 10 % of players at +5 bb/100 | ⚠️ **67 %** | $\color{#1a7f37}{\textsf{+0.093}}$ | $r \approx 0.10$ |

```mermaid
pie showData
    title Zero skill: share of all profits (%)
    "Top 20 % of players" : 70
    "Other winners" : 30
```

```mermaid
flowchart LR
    C["Profits concentrated<br/>in a few players"] --> Q{"Same players<br/>on top next period?"}
    Q -->|"no (r ≈ 0)"| L["Luck explains it"]
    Q -->|"yes (r clearly > 0)"| S["Evidence of skill"]
    classDef warn fill:#fff8c5,stroke:#bf8700,color:#0d1117
    classDef bad fill:#ffebe9,stroke:#cf222e,color:#0d1117
    classDef good fill:#dafbe1,stroke:#1a7f37,color:#0d1117
    class C warn
    class L bad
    class S good
```

Even with a real edge, persistence is **small** at 50 000 hands
($r \approx 0.1$): the noise variance (20) dwarfs the skill variance
(2.25). Persistence is the test Potter van Loon et al. (2015) use on real
data.

## ⚖️ Verdict

> [!NOTE]
> **Open.** The simulation and the formula show that concentration
> *alone* is not evidence of skill: luck produces about 70 % for the top
> 20 % in any zero-skill population. Whether real populations show a
> 20/80 split, and how much of it persists, needs hand-history data
> (FPDB-3 integration, roadmap P1).

## ❓ Open questions

* Concentration and persistence in real data, by stake and by year.
* Effect of rake, which pushes the median result below zero.

## 🔁 Reproduce

```bash
python examples/zero_skill_pareto.py
python -m pytest tests/test_models.py tests/test_sheet_maths.py
```
