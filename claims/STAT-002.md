<!--
+++
schema = 2
id = "STAT-002"
title = "A few thousand hands reveal your true winrate"
claim = "After a few thousand (or tens of thousands of) hands, your results show your true winrate."
quantifier = "comparative"
strongest_form = "After a few thousand hands, the confidence interval of a player's winrate is narrow enough to tell whether they are a winner."
weaker_forms = [
  "The interval narrows like the square root of the number of hands: a few thousand hands bound a winrate only to several bb/100, which settles nothing about small edges.",
]
scope = "Cash games; NLHE with an illustrative standard deviation of 100 bb/100."
assumptions = [
  "Hands are independent with a fixed true winrate (real winrates drift).",
  "Normal approximation for the total over many hands.",
  "Standard deviation 100 bb/100; the formula takes any value.",
]
method = "Closed-form confidence interval half-width: z * sd / sqrt(hands / 100)."
outcome = "conditional"
evidence_types = [
  "proof",
  "simulation",
]
maturity = "provisional"
model_validity = "approximate"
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

# STAT-002 · A few thousand hands reveal your true winrate

<img alt="verdict: Conditional" src="https://img.shields.io/badge/verdict-Conditional-bf8700?style=for-the-badge"> <img alt="review: unreviewed" src="https://img.shields.io/badge/review-unreviewed-8c959f?style=for-the-badge">

[← all claims](../README.md#the-corpus) · [how verdicts are reached](../docs/PROTOCOL.md) · [📘 glossary](../docs/GLOSSARY.md) · [🇫🇷 Version française](fr/STAT-002.md)

</div>

> 💬 **Claim under test**
>
> *After a few thousand (or tens of thousands of) hands, your results show your true winrate.*

**Verdict:** 🟠 **Conditional**. Holds only under the assumptions listed in the sheet. **Review:** unreviewed, not yet checked by a second contributor.

**Evidence type:** proof · simulation · **Maturity:** provisional · **Model validity:** approximate · **External validity:** untested on real data

| 🗂️ **At a glance** | |
| :-- | :-- |
| 🎯 **Scope** | Cash games; NLHE with an illustrative standard deviation of 100 bb/100. |
| 🔢 **Quantifier** | comparative — A ranking or a comparison between policies ('X beats Y'). |
| 💪 **Strongest reasonable form** | After a few thousand hands, the confidence interval of a player's winrate is narrow enough to tell whether they are a winner. |
| 🪶 **Weaker forms that survive** | — The interval narrows like the square root of the number of hands: a few thousand hands bound a winrate only to several bb/100, which settles nothing about small edges. |
| 🧪 **Method** | Closed-form confidence interval half-width: z * sd / sqrt(hands / 100). |
| 📂 **Evidence** | [`examples/variance_long_run.py`](../examples/variance_long_run.py) · [`tests/test_models.py`](../tests/test_models.py) · [`tests/test_sheet_maths.py`](../tests/test_sheet_maths.py) |
| 📚 **References** | — |

<details>
<summary>📌 <b>Assumptions the verdict depends on</b> (3)</summary>

1. Hands are independent with a fixed true winrate (real winrates drift).
2. Normal approximation for the total over many hands.
3. Standard deviation 100 bb/100; the formula takes any value.

</details>

<!-- END GENERATED HEADER -->

## 💡 In one minute

> [!TIP]
> "I'm at 5 bb/100 over 50 000 hands, so I'm a winner." Not so fast: with
> normal no-limit swings, that result is compatible with anything from
> **losing 3.8** to **winning 13.8** bb/100. The precision of a winrate
> improves only with the [**square root**](../docs/GLOSSARY.md#square-root-law) of the number of hands: four
> times more hands for twice the precision. Pinning a winrate down to
> ± 1 bb/100 takes almost **4 million** hands.

## 📖 Words to know

| word | meaning, in plain terms |
| --- | --- |
| [**winrate**](../docs/GLOSSARY.md#winrate) | average result, in big blinds per 100 hands (bb/100) |
| [**standard deviation**](../docs/GLOSSARY.md#standard-deviation) $\sigma$ | the typical swing of results per 100 hands; here 100 bb/100, a usual order of magnitude in no-limit hold'em |
| **95 % [confidence interval](../docs/GLOSSARY.md#confidence-interval)** | a range built so that, in 95 % of samples, it contains the true winrate |
| **half-width** $m$ | the "±" part of the interval: its precision |
| [**sample size**](../docs/GLOSSARY.md#sample) $n$ | number of hands played |

## 🧮 The maths

Over $n$ hands there are $n/100$ blocks of 100 hands. The average winrate
$\bar x$ has a [standard error](../docs/GLOSSARY.md#standard-error) $\sigma / \sqrt{n/100}$, and the 95 % interval
is

```math
\bar x \;\pm\; 1.96 \cdot \frac{\sigma}{\sqrt{n/100}} .
```

To get a half-width of $m$ bb/100, solve for $n$:

```math
n = 100 \cdot \left( \frac{1.96\,\sigma}{m} \right)^{2} .
```

Halving $m$ multiplies $n$ by **four**: precision is expensive.

<details>
<summary>🔎 Where the formula comes from</summary>

The result of each block of 100 hands has mean $\mu$ (the true winrate)
and standard deviation $\sigma$. The average of $k = n/100$ [independent](../docs/GLOSSARY.md#independence)
blocks has [variance](../docs/GLOSSARY.md#variance) $\sigma^2 / k$, so standard deviation $\sigma/\sqrt k$.
By the [central limit theorem](../docs/GLOSSARY.md#central-limit-theorem) it is [approximately normal](../docs/GLOSSARY.md#normal-distribution), so it falls
within $1.96$ standard deviations of $\mu$ 95 % of the time. Reversing the
statement gives the interval around $\bar x$. Setting
$1.96 \sigma/\sqrt{k} = m$ gives $k = (1.96 \sigma/m)^2$, i.e. the second
formula. $\blacksquare$

</details>

## 📊 The evidence

**Hands needed** ($\sigma$ = 100 bb/100):

| precision wanted | hands needed | |
| --- | --- | --- |
| ± 10 bb/100 | 38 415 | ✅ a few months of play |
| ± 5 bb/100 | 153 659 | ⚠️ |
| ± 2 bb/100 | 960 365 | ⚠️ |
| ± 1 bb/100 | 3 841 459 | ❌ years, during which the true winrate changes |

**The example.** 5 bb/100 over 50 000 hands:
$5 \pm 1.96 \times 100 / \sqrt{500} = 5 \pm 8.8$, so the interval is
$\color{#cf222e}{\textsf{[-3.8,}}$ $\color{#1a7f37}{\textsf{+13.8]}}$
bb/100. It contains 0: the data cannot rule out a losing player.

How the ± shrinks with volume:

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#0969da"}}}}%%
xychart-beta
    title "Half-width of the 95 % interval (bb/100), sd 100 bb/100"
    x-axis "hands" ["10k", "25k", "50k", "100k", "250k", "500k", "1M"]
    y-axis "± bb/100" 0 --> 20
    line [19.6, 12.4, 8.77, 6.2, 3.92, 2.77, 1.96]
```

```mermaid
flowchart LR
    R["Observed winrate<br/>+5 bb/100<br/>over 50k hands"] --> I["95 % interval<br/>−3.8 to +13.8"]
    I --> Q{"Contains 0?"}
    Q -->|"yes"| U["Winning not established"]
    Q -->|"no"| W["Winning, at 95 % confidence"]
    classDef warn fill:#fff8c5,stroke:#bf8700,color:#0d1117
    classDef good fill:#dafbe1,stroke:#1a7f37,color:#0d1117
    class U warn
    class W good
```

## ⚖️ Verdict

> [!WARNING]
> **Conditional.** The sample needed depends on the standard deviation
> and on the precision wanted. With typical no-limit variance, tens of
> thousands of hands only separate very large winrate differences;
> ± 1 bb/100 takes millions of hands, during which the true winrate itself
> changes.

## ❓ Open questions

Use per-player standard deviations from FPDB-3 data instead of an
illustrative value; account for all-in adjusted results.

## 🔁 Reproduce

```bash
python examples/variance_long_run.py
python -m pytest tests/test_models.py tests/test_sheet_maths.py
```
