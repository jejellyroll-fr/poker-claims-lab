<!--
+++
schema = 2
id = "STAT-003"
title = "Variance disappears in the long run"
claim = "In the long run, variance disappears and results converge to expectation."
quantifier = "universal"
strongest_form = "Over a large enough number of hands, variance stops mattering and results converge to the expectation."
weaker_forms = [
  "Relative swings shrink like one over the square root of the number of hands, but absolute swings in chips grow; no finite sample removes variance.",
]
scope = "Cash games, total results of one player."
assumptions = [
  "Hands are independent with a fixed true winrate of 2 bb/100 and sd 100 bb/100.",
  "Normal approximation for the total over many hands.",
]
method = "Closed-form spread of the total result and probability of being far below expectation as the sample grows."
outcome = "contradicted"
evidence_types = [
  "proof",
  "counterexample",
  "simulation",
]
maturity = "provisional"
model_validity = "exact"
external_validity = "untested"
evidence = [
  "examples/variance_long_run.py",
  "tests/test_models.py",
  "tests/test_sheet_maths.py",
]
references = []
review = "unreviewed"
+++
-->
<!-- BEGIN GENERATED HEADER: edit the front matter above, then run `python -m poker_claims_lab render` -->
<div align="center">

# STAT-003 · Variance disappears in the long run

<img alt="verdict: Contradicted" src="https://img.shields.io/badge/verdict-Contradicted-cf222e?style=for-the-badge"> <img alt="review: unreviewed" src="https://img.shields.io/badge/review-unreviewed-8c959f?style=for-the-badge">

[← all claims](../README.md#the-corpus) · [how verdicts are reached](../docs/PROTOCOL.md) · [📘 glossary](../docs/GLOSSARY.md) · [🇫🇷 Version française](fr/STAT-003.md)

</div>

> 💬 **Claim under test**
>
> *In the long run, variance disappears and results converge to expectation.*

**Verdict:** 🔴 **Contradicted**. Reproducible evidence contradicts the claim as stated, in its scope. **Review:** unreviewed, not yet checked by a second contributor.

**Evidence type:** proof · counter-example · simulation · **Maturity:** provisional · **Model validity:** exact · **External validity:** untested on real data

| 🗂️ **At a glance** | |
| :-- | :-- |
| 🎯 **Scope** | Cash games, total results of one player. |
| 🔢 **Quantifier** | universal — Every case in scope ('always', 'any', 'never'). One counter-example refutes it. |
| 💪 **Strongest reasonable form** | Over a large enough number of hands, variance stops mattering and results converge to the expectation. |
| 🪶 **Weaker forms that survive** | — Relative swings shrink like one over the square root of the number of hands, but absolute swings in chips grow; no finite sample removes variance. |
| 🧪 **Method** | Closed-form spread of the total result and probability of being far below expectation as the sample grows. |
| 📂 **Evidence** | [`examples/variance_long_run.py`](../examples/variance_long_run.py) · [`tests/test_models.py`](../tests/test_models.py) · [`tests/test_sheet_maths.py`](../tests/test_sheet_maths.py) |
| 📚 **References** | — |

<details>
<summary>📌 <b>Assumptions the verdict depends on</b> (2)</summary>

1. Hands are independent with a fixed true winrate of 2 bb/100 and sd 100 bb/100.
2. Normal approximation for the total over many hands.

</details>

<!-- END GENERATED HEADER -->

## 💡 In one minute

> [!TIP]
> "[Variance](../docs/GLOSSARY.md#variance) evens out in the [long run](../docs/GLOSSARY.md#law-of-large-numbers)" confuses two quantities. Your
> **average** result per hand does settle down to your true [winrate](../docs/GLOSSARY.md#winrate). But
> the gap between your **total** result and what you "should" have won
> keeps **growing**, like the [square root](../docs/GLOSSARY.md#square-root-law) of the number of hands. Luck
> never evens out; a winning player simply **outgrows** it, because the
> edge grows faster (in proportion to the hands).

## 📖 Words to know

| word | meaning, in plain terms |
| --- | --- |
| **expected result** ([EV](../docs/GLOSSARY.md#expected-value)) | what you would win on average with your true winrate: here 2 bb per 100 hands |
| **total result** | the chips actually won over all the hands played |
| [**standard deviation**](../docs/GLOSSARY.md#standard-deviation) $\sigma$ | the typical swing per 100 hands, here 100 bb |
| **buy-in** | 100 big blinds; 10 buy-ins = 1 000 bb |
| **$\sqrt n$** | the square root of $n$: it grows, but slower and slower (×10 hands → ×3.16 swing) |

## 🧮 The maths

Play $n$ hands, i.e. $k = n/100$ blocks of 100, with true winrate $\mu$
and standard deviation $\sigma$ per block:

```math
\underbrace{\text{expected total} = \mu\,k}_{\text{grows like } n}
\qquad
\underbrace{\text{sd of the total} = \sigma\sqrt{k}}_{\text{grows like } \sqrt n}
\qquad
\underbrace{\text{sd of the average} = \sigma / \sqrt{k}}_{\text{shrinks like } 1/\sqrt n}
```

Two consequences, with $\Phi$ the [standard normal](../docs/GLOSSARY.md#normal-distribution) distribution function:

```math
\Pr[\text{at least } D \text{ below EV}] = \Phi\!\left(-\frac{D}{\sigma\sqrt k}\right) \xrightarrow[k\to\infty]{} \tfrac12,
\qquad
\Pr[\text{losing overall}] = \Phi\!\left(-\frac{\mu\sqrt k}{\sigma}\right) \xrightarrow[k\to\infty]{} 0 .
```

* The chance of being 10 buy-ins **behind expectation** goes **up**, to
  50 %: the swing outgrows any fixed amount.
* The chance of being **a net loser** goes **down**, to 0: the edge
  $\mu k$ outgrows the swing $\sigma\sqrt k$.

<details>
<summary>🔎 Proof</summary>

The total is a sum of $k$ [independent](../docs/GLOSSARY.md#independence) blocks with mean $\mu$ and variance
$\sigma^2$: its mean is $\mu k$ and its variance $k\sigma^2$ (variances of
independent terms add), so its standard deviation is $\sigma\sqrt k$. The
average is the total divided by $k$: standard deviation $\sigma/\sqrt k$.
By the [central limit theorem](../docs/GLOSSARY.md#central-limit-theorem) the total is approximately normal, so

* being at least $D$ below its mean has [probability](../docs/GLOSSARY.md#probability)
  $\Phi(-D/(\sigma\sqrt k))$; the argument tends to 0 and $\Phi(0) = \tfrac12$;
* being below 0 has probability $\Phi(-\mu k/(\sigma\sqrt k)) = \Phi(-\mu\sqrt k/\sigma)$;
  for $\mu \gt 0$ the argument tends to $-\infty$ and $\Phi \to 0$. $\blacksquare$

</details>

## 📊 The evidence

True winrate 2 bb/100, $\sigma$ = 100 bb/100:

| hands | sd of total (bb) | P(≥ 10 buy-ins below EV) | P(losing overall) |
| --- | --- | --- | --- |
| 10 000 | 1 000 | 15.9 % | $\color{#cf222e}{\textsf{42.1}}$ % |
| 100 000 | 3 162 | 37.6 % | 26.4 % |
| 1 000 000 | 10 000 | 46.0 % | 2.3 % |
| 10 000 000 | 31 623 | $\color{#cf222e}{\textsf{48.7}}$ % | $\color{#1a7f37}{\approx \textsf{0}}$ % |

The expected total (middle line) and the band that contains the total
95 % of the time (outer lines), in big blinds:

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#cf222e, #0969da, #1a7f37"}}}}%%
xychart-beta
    title "Total result after n hands (bb): 95 % band around EV"
    x-axis "hands" ["0", "100k", "250k", "500k", "1M", "2M", "4M"]
    y-axis "bb" -10000 --> 120000
    line [0, -4198, -4800, -3859, 400, 12281, 40800]
    line [0, 2000, 5000, 10000, 20000, 40000, 80000]
    line [0, 8198, 14800, 23859, 39600, 67719, 119200]
```

The band **widens** (luck grows), but the middle line rises faster: the
lower edge only climbs above 0 after about a million hands.

```mermaid
flowchart LR
    N["More hands"] --> A["Average per hand<br/>→ true winrate<br/>(noise ÷ √n)"]
    N --> T["Total vs EV<br/>gap grows<br/>(noise × √n)"]
    N --> E["Edge in total<br/>grows × n"]
    E & T --> W["Winner's chance of<br/>being behind overall → 0"]
    classDef good fill:#dafbe1,stroke:#1a7f37,color:#0d1117
    classDef bad fill:#ffebe9,stroke:#cf222e,color:#0d1117
    class A,E,W good
    class T bad
```

## ⚖️ Verdict

> [!CAUTION]
> **Counter-example.** Variance does not disappear: the gap between
> results and expectation *grows* with volume. What survives: for a
> player with a positive edge, the probability of being a net loser tends
> to zero, because the edge (∝ n) outgrows the noise (∝ √n).

## ❓ Open questions

Downswing length and depth distributions (requires path simulation, not
only end-point distributions).

## 🔁 Reproduce

```bash
python examples/variance_long_run.py
python -m pytest tests/test_models.py tests/test_sheet_maths.py
```
