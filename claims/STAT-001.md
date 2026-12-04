+++
id = "STAT-001"
title = "Pareto concentration of profits shows skill"
claim = "About 20 % of players earn about 80 % of poker profits, and this concentration reflects skill."
status = "open"
review = "unreviewed"
scope = "Populations of online cash-game players."
assumptions = [
  "Per-player totals are approximately normal (central limit theorem), sd 100 bb/100.",
  "Simulated players are independent; rake is ignored.",
]
method = "Simulate zero-skill populations to get the null distribution; planned: measure concentration and persistence in real data."
evidence = ["examples/zero_skill_pareto.py", "tests/test_models.py"]
references = ["vanloon2015"]
+++

## Claim

"Poker follows the 80/20 rule: a small group of winners takes most of the
money because they are better."

## What the simulation shows

In a population of 10 000 players where **nobody has an edge** (50 000 hands
each), the top 20 % of players still earn about 70 % of all profits. Strong
concentration of profits is what luck alone produces.

What luck does not produce is **persistence**: the correlation between the
same players' results over two disjoint periods is about 0 (r ≈ −0.01) in
the zero-skill population. With 10 % of players given a real +5 bb/100 edge,
persistence becomes positive but small at this sample size (r ≈ +0.09).
Persistence is the test Potter van Loon et al. (2015) use on real data.

## Why the claim stays open

The simulation only shows that concentration *alone* is not evidence of
skill. Whether real populations show a 20/80 split, and how much of it
persists, needs hand-history data (FPDB-3 integration, roadmap P1).

## Open questions

* Concentration and persistence in real data, by stake and by year.
* Effect of rake, which pushes the median result below zero.
