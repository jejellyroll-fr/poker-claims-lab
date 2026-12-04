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
