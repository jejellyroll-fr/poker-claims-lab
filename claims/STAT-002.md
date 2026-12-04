+++
id = "STAT-002"
title = "A few thousand hands reveal your true winrate"
claim = "After a few thousand (or tens of thousands of) hands, your results show your true winrate."
status = "conditional"
review = "unreviewed"
scope = "Cash games; NLHE with an illustrative standard deviation of 100 bb/100."
assumptions = [
  "Hands are independent with a fixed true winrate (real winrates drift).",
  "Normal approximation for the total over many hands.",
  "Standard deviation 100 bb/100; the formula takes any value.",
]
method = "Closed-form confidence interval half-width: z * sd / sqrt(hands / 100)."
evidence = ["examples/variance_long_run.py", "tests/test_models.py"]
references = []
+++

## Claim

"I'm at 5 bb/100 over 50k hands, so I'm a winning player."

## Analysis

With sd = 100 bb/100, a 95 % interval of half-width *m* bb/100 needs:

| precision | hands |
| --- | --- |
| ± 10 bb/100 | 38 415 |
| ± 5 bb/100 | 153 659 |
| ± 2 bb/100 | 960 365 |
| ± 1 bb/100 | 3 841 459 |

An observed 5 bb/100 over 50 000 hands gives a 95 % interval of
[−3.8, +13.8] bb/100: consistent with losing.

## Verdict

**Conditional.** The sample needed depends on the standard deviation and on
the precision wanted. With typical NLHE variance, tens of thousands of hands
only separate very large winrate differences; ± 1 bb/100 takes millions of
hands, during which the true winrate itself changes.

## Open questions

Use per-player standard deviations from FPDB-3 data instead of an
illustrative value; account for all-in adjusted results.
