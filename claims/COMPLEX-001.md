<!--
+++
schema = 2
id = "COMPLEX-001"
title = "More complex games give bigger edges"
claim = "The more complex a poker variant, the larger the edge a skilled player necessarily has."
quantifier = "comparative"
strongest_form = "The more complex a game variant is (more betting options, deeper stacks, more players), the larger the edge available to the better player."
weaker_forms = [
  "Edge size depends on how often the opponent errs and on the value of each decision; complexity can add decisions while adding variance and shrinking each spot's value.",
]
scope = "Two-player games; computed exactly in Kuhn poker."
assumptions = [
  "Edge means expected chips per hand against a given opponent.",
  "Complexity is measured by the size of the game (number of information sets).",
]
method = "Exact best-response edge in Kuhn poker (12 information sets) against simple non-equilibrium opponents."
outcome = "contradicted"
evidence_types = [
  "proof",
  "counterexample",
]
maturity = "provisional"
model_validity = "exact"
external_validity = "untested"
evidence = [
  "examples/kuhn_gto_vs_best_response.py",
  "tests/test_kuhn.py",
]
references = [
  "kuhn1950",
]
review = "unreviewed"
+++
-->
<!-- BEGIN GENERATED HEADER: edit the front matter above, then run `python -m poker_claims_lab render` -->
<div align="center">

# COMPLEX-001 · More complex games give bigger edges

<img alt="verdict: Contradicted" src="https://img.shields.io/badge/verdict-Contradicted-cf222e?style=for-the-badge"> <img alt="review: unreviewed" src="https://img.shields.io/badge/review-unreviewed-8c959f?style=for-the-badge">

[← all claims](../README.md#the-corpus) · [how verdicts are reached](../docs/PROTOCOL.md) · [📘 glossary](../docs/GLOSSARY.md) · [🇫🇷 Version française](fr/COMPLEX-001.md)

</div>

> 💬 **Claim under test**
>
> *The more complex a poker variant, the larger the edge a skilled player necessarily has.*

**Verdict:** 🔴 **Contradicted**. Reproducible evidence contradicts the claim as stated, in its scope. **Review:** unreviewed, not yet checked by a second contributor.

**Evidence type:** proof · counter-example · **Maturity:** provisional · **Model validity:** exact · **External validity:** untested on real data

| 🗂️ **At a glance** | |
| :-- | :-- |
| 🎯 **Scope** | Two-player games; computed exactly in Kuhn poker. |
| 🔢 **Quantifier** | comparative — A ranking or a comparison between policies ('X beats Y'). |
| 💪 **Strongest reasonable form** | The more complex a game variant is (more betting options, deeper stacks, more players), the larger the edge available to the better player. |
| 🪶 **Weaker forms that survive** | — Edge size depends on how often the opponent errs and on the value of each decision; complexity can add decisions while adding variance and shrinking each spot's value. |
| 🧪 **Method** | Exact best-response edge in Kuhn poker (12 information sets) against simple non-equilibrium opponents. |
| 📂 **Evidence** | [`examples/kuhn_gto_vs_best_response.py`](../examples/kuhn_gto_vs_best_response.py) · [`tests/test_kuhn.py`](../tests/test_kuhn.py) |
| 📚 **References** | [Kuhn (1950)](https://doi.org/10.1515/9781400881727-010) |

<details>
<summary>📌 <b>Assumptions the verdict depends on</b> (2)</summary>

1. Edge means expected chips per hand against a given opponent.
2. Complexity is measured by the size of the game (number of information sets).

</details>

<!-- END GENERATED HEADER -->

## 💡 In one minute

> [!TIP]
> An **edge** is not a property of a game: it is a property of **two
> strategies facing each other**. [Kuhn poker](../docs/GLOSSARY.md#kuhn-poker) has only 12 decision points,
> yet a well-adapted player wins
> $\color{#1a7f37}{\textsf{+0.333}}$ chip per hand against a reckless
> one, a swing of almost 0.39 chip with an ante of 1. And in a game of
> *any* size, two players using the same strategy have **zero** edge.
> Complexity may make mistakes more frequent, but that is a question
> about players, to be measured, not a mathematical consequence.

## 📖 Words to know

| word | meaning, in plain terms |
| --- | --- |
| **edge** | how much one player wins from another on average, per hand, here in chips |
| [**information set**](../docs/GLOSSARY.md#information-set) | a decision point as the player sees it: their card plus the actions so far. Kuhn poker has 12 |
| **symmetric game** | a game where both seats are the same once players switch seats (rotation of the button) |
| [**best response**](../docs/GLOSSARY.md#best-response) | the most profitable strategy against one fixed opponent strategy |
| [**game value**](../docs/GLOSSARY.md#game-value) | P1's result when both play [equilibrium](../docs/GLOSSARY.md#nash-equilibrium); in Kuhn, −1/18 ≈ −0.0556 |

## 🧮 The maths

Write $u(s, t)$ for what strategy $s$ wins per hand against strategy $t$.
The edge depends on **both** arguments: the game only fixes the function
$u$, not the values it takes.

**Equal strategies, zero edge.** In a two-player [zero-sum](../docs/GLOSSARY.md#zero-sum) game where
players alternate seats, a player using $s$ against an opponent also
using $s$ wins on average, over one rotation:

```math
\text{edge}(s, s) = \tfrac12 \bigl(u_{\text{seat 1}}(s, s) + u_{\text{seat 2}}(s, s)\bigr)
= \tfrac12 \bigl(u_{\text{seat 1}}(s, s) - u_{\text{seat 1}}(s, s)\bigr) = 0 .
```

This holds for Kuhn poker and for no-limit hold'em alike: the size of the
game never enters.

<details>
<summary>🔎 Proof</summary>

Zero-sum means that in every hand the seat-2 player wins exactly what the
seat-1 player loses: $u_{\text{seat 2}}(s, t) = -u_{\text{seat 1}}(t, s)$
(the seat-1 player is now the one using $t$). With $t = s$ this gives
$u_{\text{seat 2}}(s, s) = -u_{\text{seat 1}}(s, s)$, and averaging the two
seats gives 0. $\blacksquare$

</details>

## 📊 The evidence

Kuhn poker, P1's best response against three P2 strategies (chips per
hand; the game value is −0.0556):

| P2 plays | P1 best response wins | edge over the game value |
| --- | --- | --- |
| always bets and calls | $\color{#1a7f37}{\textsf{+0.3333}}$ | ✅ +0.3889 |
| never bluffs, calls only K | $\color{#1a7f37}{\textsf{+0.1667}}$ | ✅ +0.2222 |
| equilibrium | −0.0556 | ⚪ 0 |

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#1a7f37"}}}}%%
xychart-beta
    title "Edge over the game value in Kuhn poker (12 information sets)"
    x-axis ["P2 always aggressive", "P2 never bluffs", "P2 equilibrium"]
    y-axis "chips per hand" 0 --> 0.4
    bar [0.3889, 0.2222, 0]
```

A large edge needs a large **mistake** by one player, not a large game:

```mermaid
flowchart LR
    G["Complex game<br/>(PLO, mixed games)"] -.->|"maybe: to be measured<br/>on real players"| M["More or bigger<br/>mistakes"]
    M --> E["Bigger edges"]
    K["Tiny game<br/>(Kuhn, 12 decisions)"] -->|"proved above"| E2["Large edge when one<br/>player plays badly"]
    S["Same strategy<br/>on both sides"] -->|"proved above"| Z["Zero edge,<br/>whatever the game"]
    classDef warn fill:#fff8c5,stroke:#bf8700,color:#0d1117
    classDef good fill:#dafbe1,stroke:#1a7f37,color:#0d1117
    classDef info fill:#ddf4ff,stroke:#0969da,color:#0d1117
    class G,M,E warn
    class K,E2 good
    class S,Z info
```

## ⚖️ Verdict

> [!CAUTION]
> **Counter-example** to the universal claim. Complexity does not create
> edges by itself: a tiny game supports a large edge, and any game gives
> zero edge between equal strategies. What survives, as an open empirical
> question: in real populations, does the spread of [winrates](../docs/GLOSSARY.md#winrate) grow with
> game complexity?

## ❓ Open questions

Compare winrate dispersion across variants in hand-history data, at
comparable stakes and with the same players where possible.

## 🔁 Reproduce

```bash
python examples/kuhn_gto_vs_best_response.py
python -m pytest tests/test_kuhn.py
```
