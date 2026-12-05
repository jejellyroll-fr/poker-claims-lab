<!--
+++
id = "HEUR-001"
title = "Heuristics generalise across spots"
claim = "A heuristic that works in the spots where it was designed (e.g. 'c-bet small on dry boards') works about as well in other spots."
status = "open"
review = "unreviewed"
scope = "Postflop heuristics in NLHE, judged by EV loss per decision against a stated baseline policy."
assumptions = [
  "A heuristic is a rule mapping observable features (board, position, stacks) to an action or frequency.",
  "Its quality is its EV loss per decision against a pre-registered baseline policy (an equilibrium approximation or an exploitative reference), in bb per decision.",
  "'Works about as well' means: the hold-out loss exceeds the development loss by less than a pre-registered margin delta, AND the hold-out loss stays below a pre-registered absolute ceiling.",
  "Development and hold-out spots are disjoint and split by a variable the heuristic does not use; nothing from the hold-out set is used to design the heuristic.",
  "Confidence bounds use the normal approximation, at the level of the independent unit (decision, hand or board cluster), with a Bonferroni correction when several heuristics or subgroups are tested.",
]
method = "Pre-registered non-inferiority test of the degradation (hold-out minus development loss) against a margin delta, plus an absolute-loss ceiling; outcome classes supported within margin / fails / inconclusive. Illustrated on seeded synthetic losses; to be run on solved spots."
evidence = ["examples/heur001_noninferiority.py", "tests/test_noninferiority.py"]
references = []
+++
-->
<!-- BEGIN GENERATED HEADER: edit the front matter above, then run `python -m poker_claims_lab render` -->
<div align="center">

# HEUR-001 · Heuristics generalise across spots

<img alt="verdict: Open" src="https://img.shields.io/badge/verdict-Open-8c959f?style=for-the-badge"> <img alt="review: unreviewed" src="https://img.shields.io/badge/review-unreviewed-8c959f?style=for-the-badge">

[← all claims](../README.md#the-corpus) · [how verdicts are reached](../docs/PROTOCOL.md)

</div>

> 💬 **Claim under test**
>
> *A heuristic that works in the spots where it was designed (e.g. 'c-bet small on dry boards') works about as well in other spots.*

**Verdict:** ⚪ **Open**. Not assessed yet: tooling or data still missing. **Review:** unreviewed, not yet checked by a second contributor.

| 🗂️ **At a glance** | |
| :-- | :-- |
| 🎯 **Scope** | Postflop heuristics in NLHE, judged by EV loss per decision against a stated baseline policy. |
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

## Claim

The hypothesis tested here: *a simplified rule that works on the spots used
to design it works about as well on other spots*. For example "on dry boards,
c-bet small at high frequency" might be designed from a sample of solved
spots and then applied everywhere. This is an independently formulated
hypothesis, not a quotation or an assessment of any particular speaker.

## In plain words

* A **heuristic** is a simple rule of thumb that replaces a full solution.
* Its **EV loss** is how many big blinds per decision it gives up compared
  with a reference strategy (the *baseline*).
* The **development set** is the group of spots used to build the rule. The
  **hold-out set** is a separate group of spots it has never seen.
* The **degradation** is how much more the rule loses on the hold-out set
  than on the development set.

A rule "generalises" if the degradation is small **and** the rule is not bad
in the first place.

## Why the old criterion was wrong

This sheet used to say: *a heuristic generalises if the hold-out loss is not
significantly larger than the development loss*. That criterion fails in
both directions:

* **A small study almost never finds a significant difference.** With 30
  decisions per set, a rule whose loss nearly doubles still "passes"
  (scenario 2 below).
* **A large study finds even harmless differences significant.** With 4,000
  decisions per set, a 0.01 bb/decision degradation "fails" although nobody
  would care (scenario 1).

"Not significant" means "we could not tell". It never means "equal".

## The protocol

```mermaid
flowchart TD
    P["1. Pre-register<br/>heuristic, features, baseline, metric,<br/>margin δ, ceiling, α, split, clusters"] --> S["2. Split spots by a variable<br/>the heuristic does not use"]
    S --> D["3. Development set<br/>design / tune the rule"]
    S --> H["4. Hold-out set<br/>used once, for the test"]
    D --> L["5. Mean EV loss per decision<br/>on each set, with standard errors"]
    H --> L
    L --> T{"6. Upper bound of the<br/>degradation below δ?"}
    T -- "yes" --> C{"7. Upper bound of the<br/>hold-out loss below the ceiling?"}
    T -- "lower bound above δ" --> F[fails]
    T -- "interval touches δ" --> I[inconclusive]
    C -- yes --> OK[supported within margin]
    C -- "lower bound above ceiling" --> F
    C -- "interval touches ceiling" --> I
```

The full checklist is in
[docs/PREREGISTRATION_TEMPLATE.md](../docs/PREREGISTRATION_TEMPLATE.md).
The key rules:

1. **Margin δ, fixed in advance**, in explicit units: the largest
   degradation that would not matter in practice. The example uses 0.05 bb
   per decision; that number is an illustration, not a universal threshold.
2. **Non-inferiority test.** H0: degradation ≥ δ, against H1: degradation
   < δ. H1 is accepted only if the one-sided (1 − α) upper confidence bound
   is **strictly** below δ. A bound equal to δ is not enough.
3. **Absolute ceiling, fixed in advance.** A rule that loses 0.6 bb per
   decision on both sets has no degradation, and is still bad.
4. **Equivalence instead of non-inferiority?** If the claim is "no
   difference either way" (not just "not worse"), use two one-sided tests
   (TOST): the (1 − 2α) interval must lie inside (−δ, +δ).
5. **Count the right unit.** Decisions on the same board or in the same hand
   are not independent. Compute standard errors per cluster.
6. **Several heuristics or subgroups?** Divide α by their number
   (Bonferroni).
7. **Three outcomes**: *supported within margin*, *fails* (degradation
   above δ, or loss above the ceiling), *inconclusive*. An interval that
   overlaps the margin can never give *supported*.

## Toy example

Synthetic, seeded losses (`examples/heur001_noninferiority.py`), spread 0.25
bb per decision, margin δ = 0.05, ceiling 0.30, one-sided α = 0.05:

| scenario | decisions per set | degradation [90 % CI] | hold-out loss | verdict | old criterion |
| --- | ---: | --- | ---: | --- | --- |
| 1 well powered, small degradation | 4,000 | +0.012 [+0.003, +0.021] | 0.112 | **supported within margin** | does not generalise |
| 2 underpowered | 30 | +0.091 [−0.023, +0.205] | 0.197 | **inconclusive** | generalises |
| 3 clearly worse on new spots | 4,000 | +0.153 [+0.144, +0.162] | 0.251 | **fails** (above δ) | does not generalise |
| 4 equally bad on both sets | 4,000 | −0.000 [−0.009, +0.009] | 0.598 | **fails** (above the ceiling) | generalises |
| 5a 40 boards, boards ignored | 4,000 | +0.001 [−0.011, +0.013] | 0.152 | supported within margin | generalises |
| 5b 40 boards, board clusters | 4,000 | +0.001 [−0.080, +0.081] | 0.152 | **inconclusive** | generalises |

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

* Scenario 2 is the trap the old criterion fell into: the interval is so wide
  that it is compatible with no degradation **and** with a degradation four
  times the margin.
* Scenario 4 shows why the ceiling is needed.
* Scenarios 5a and 5b use the **same data**. 4,000 decisions come from only
  40 boards, and decisions on the same board share a board effect. Treating
  them as 4,000 independent decisions makes the interval about 7 times too narrow
  and wrongly gives *supported*.

How many decisions does a study need? With spread 0.25 and no true
degradation, the chance of concluding *supported* (the **power**) is 19 % with
30 decisions per set, 41 % with 100, 80 % with 310, and 100 % with 1,000
(independent decisions).

## Verdict

**Open.** The protocol is now defined and implemented
(`poker_claims_lab.noninferiority`), and the toy example shows each outcome
class. No real heuristic has been tested yet: that needs solved spots as a
baseline (poker-eval CFR solver), a pre-registered study and a hold-out set.

## Open questions

* Which baseline: a solver equilibrium (is the heuristic a good
  *approximation*?) or a best response to a population (is it *profitable*)?
  The two can disagree (see GTO-001, GTO-002).
* Which margin is economically meaningful for a given format and stake?
* Paired designs: evaluating the heuristic and the baseline on the same
  spots removes spot-to-spot noise from the loss itself.
