+++
id = "HEUR-001"
title = "Heuristics generalise across spots"
claim = "A heuristic that works in the spots where it was learned (e.g. 'c-bet small on dry boards') works in other spots too."
status = "open"
review = "unreviewed"
scope = "Postflop heuristics in NLHE."
assumptions = [
  "A heuristic is a rule mapping observable features (board, position, stacks) to an action or frequency.",
]
method = "Planned: out-of-sample validation. Fit or state the heuristic on one set of spots, measure its EV loss against solved or empirical baselines on a disjoint set."
evidence = []
references = []
+++

## Claim

Simplified rules ("on dry boards, c-bet small at high frequency") are taught
from a sample of solved spots and then applied everywhere.

## Why it is open

Testing generalisation needs two things this repository does not have yet:

1. a set of solved spots to serve as baselines (poker-eval CFR solver), and
2. a hold-out protocol: the spots used to state the heuristic must not be
   used to evaluate it.

## Planned protocol

* Pre-register the heuristic and its feature definitions.
* Split spots by a variable the heuristic does not use (e.g. stack depth,
  or board rank classes) into a development set and a hold-out set.
* Report EV loss versus the baseline on both sets, with confidence
  intervals. A heuristic generalises if hold-out loss is not significantly
  larger than development loss.

## Open questions

Which baseline: solver equilibrium (is the heuristic a good *approximation*?)
or best response to a population (is it *profitable*)? The two can disagree
(see GTO-001, GTO-002).
