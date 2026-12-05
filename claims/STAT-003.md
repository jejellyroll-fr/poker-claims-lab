<!--
+++
id = "STAT-003"
title = "Variance disappears in the long run"
claim = "In the long run, variance disappears and results converge to expectation."
status = "counterexample"
review = "unreviewed"
scope = "Cash games, total results of one player."
assumptions = [
  "Hands are independent with a fixed true winrate of 2 bb/100 and sd 100 bb/100.",
  "Normal approximation for the total over many hands.",
]
method = "Closed-form spread of the total result and probability of being far below expectation as the sample grows."
evidence = ["examples/variance_long_run.py", "tests/test_models.py"]
references = []
+++
-->
<!-- BEGIN GENERATED HEADER: edit the front matter above, then run `python -m poker_claims_lab render` -->
<div align="center">

# STAT-003 · Variance disappears in the long run

<img alt="verdict: Counter-example" src="https://img.shields.io/badge/verdict-Counter--example-cf222e?style=for-the-badge"> <img alt="review: unreviewed" src="https://img.shields.io/badge/review-unreviewed-8c959f?style=for-the-badge">

[← all claims](../README.md#the-corpus) · [how verdicts are reached](../docs/PROTOCOL.md)

</div>

> 💬 **Claim under test**
>
> *In the long run, variance disappears and results converge to expectation.*

**Verdict:** 🔴 **Counter-example**. A reproducible counter-example refutes the claim as stated. **Review:** unreviewed, not yet checked by a second contributor.

| | |
| :-- | :-- |
| 🎯 **Scope** | Cash games, total results of one player. |
| 🧪 **Method** | Closed-form spread of the total result and probability of being far below expectation as the sample grows. |
| 📂 **Evidence** | [`examples/variance_long_run.py`](../examples/variance_long_run.py) · [`tests/test_models.py`](../tests/test_models.py) |
| 📚 **References** | — |

<details>
<summary>📌 <b>Assumptions the verdict depends on</b> (2)</summary>

1. Hands are independent with a fixed true winrate of 2 bb/100 and sd 100 bb/100.
2. Normal approximation for the total over many hands.

</details>

<!-- END GENERATED HEADER -->

## Claim

"Variance evens out in the long run."

## Analysis

Two different quantities are mixed up:

* the **average** result per hand converges to the true winrate (its
  standard error falls like 1/√n);
* the **total** result's deviation from expectation *grows* like √n.

| hands | sd of total (bb) | P(≥ 10 buy-ins below EV) | P(losing overall) |
| --- | --- | --- | --- |
| 10 000 | 1 000 | 15.9 % | 42.1 % |
| 100 000 | 3 162 | 37.6 % | 26.4 % |
| 1 000 000 | 10 000 | 46.0 % | 2.3 % |
| 10 000 000 | 31 623 | 48.7 % | ≈ 0 % |

The chance of being at least 1 000 bb (10 buy-ins) behind expectation
*increases* with volume, towards 50 %. Luck does not "even out"; it is
outgrown by the edge, which grows like n.

## Verdict

**Counter-example.** What survives: for a player with a positive edge, the
probability of being a net loser tends to zero, because the edge (∝ n)
outgrows the noise (∝ √n). The noise itself never disappears.

## Open questions

Downswing length and depth distributions (requires path simulation, not
only end-point distributions).
