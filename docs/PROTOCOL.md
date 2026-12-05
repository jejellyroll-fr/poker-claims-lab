# Scientific protocol

This page explains how poker-claims-lab turns a poker statement into a
verdict that anyone can check. No prior knowledge of statistics or game
theory is needed to follow it; technical words are explained in the
[glossary](#glossary) at the end.

## The idea in one picture

```mermaid
flowchart LR
    A["A statement about poker<br/><i>'protection bets are profitable'</i>"] --> B["1. Write it as a<br/>neutral hypothesis"]
    B --> C["2. Fix the scope<br/>and the assumptions"]
    C --> D["3. Test it<br/>(maths, simulation, data)"]
    D --> E["4. Give a verdict<br/>open · conditional · counter-example<br/>supported · refuted"]
    E --> F["5. Someone else<br/>re-runs it (review)"]
    F -. new evidence .-> D
```

Each statement gets one **claim sheet** in [`claims/`](../claims). The sheet
holds the hypothesis, its limits, the verdict, and links to the scripts and
tests that produce every number. Because those scripts run in CI, a sheet
cannot quietly drift away from its evidence.

poker-claims-lab examines **claims, not people**. The
[editorial policy](EDITORIAL_POLICY.md) explains what that means in practice.

## 1. Stating the claim

* Write the claim as a **neutral, stand-alone hypothesis**: a sentence that
  can be true or false, such as "if the opponent can call profitably, the
  bet is pointless".
* Test its **strongest reasonable form**. If you only refute a weak,
  badly worded version (a *straw man*), you have not refuted anything.
* If the statement is universal ("always", "any", "never"), test that
  universal form *and* say which weaker form survives. One counter-example
  is enough to break "always"; it does not prove "never".
* Do **not** say who made the claim. No names of educators, coaches,
  schools, channels or organisations, no links, timestamps, screenshots or
  identifiable quotes.
* Do **not** say a claim is "common", "widely taught" or "what X says"
  unless that statement is itself backed by evidence. When a hypothesis was
  inspired by a source, the sheet can say: *"This is an independently
  formulated hypothesis, not a quotation or an assessment of any
  particular speaker."*

Scientific publications, theorems, datasets and software that the work
relies on are still cited normally (see [REFERENCES.md](REFERENCES.md)).

## 2. Scope and assumptions

A verdict is only true **somewhere** and **under some conditions**. Every
sheet lists both:

* **scope**: game, street, format, stack depths, population.
* **assumptions**: every modelling choice the verdict depends on, including
  the convenient ones (e.g. "the hand is checked down if hero checks",
  "results are [independent](GLOSSARY.md#independence) across hands", "[ICM](GLOSSARY.md#icm) finish [probabilities](GLOSSARY.md#probability) are
  proportional to chips").

Changing an assumption is a **new experiment**, not a refutation.

> **Example.** EV-001 assumes that if hero checks, nobody bets afterwards.
> Someone who thinks villain would bluff after a check is not "refuting"
> EV-001: they are proposing a different model, which deserves its own test.

## 3. Verdicts

```mermaid
flowchart TD
    S[Claim sheet] --> Q1{Has it been<br/>tested yet?}
    Q1 -- no --> OPEN[open]
    Q1 -- yes --> Q2{Is there a concrete case<br/>where it fails as stated?}
    Q2 -- yes --> Q3{Does it still hold<br/>under some stated<br/>assumptions?}
    Q3 -- "yes, and we show both sides" --> COND[conditional]
    Q3 -- "we show the failing case" --> CE[counterexample]
    Q2 -- no --> Q4{Proof or replicated<br/>out-of-sample evidence<br/>in its whole scope?}
    Q4 -- "yes, it holds" --> SUP[supported]
    Q4 -- "yes, it fails everywhere" --> REF[refuted]
    Q4 -- not yet --> OPEN
```

| status | meaning | minimum evidence |
| --- | --- | --- |
| `open` | not assessed yet | a description of how it will be assessed |
| `conditional` | true under the listed assumptions, false outside them | a model or script showing both sides |
| `counterexample` | a concrete, reproducible case contradicts the claim as stated | a script or test that exhibits the case |
| `supported` | a proof, or replicated out-of-sample evidence, supports the claim in scope | proof or data + analysis |
| `refuted` | evidence contradicts the claim across its whole stated scope | proof or data + analysis |

A single counter-example refutes a universal claim; it does **not** show that
the opposite is true. `counterexample` sheets must say which weaker claim
survives.

### "Not significant" is not "equal"

A frequent mistake is to read a non-significant difference as proof that two
things are the same. A small study almost never finds a significant
difference, even when a large one exists. To claim that a difference is
**small enough not to matter**, a sheet must:

1. fix in advance a **margin** δ: the largest difference that would not
   matter in practice, in explicit units (e.g. 0.1 bb per decision);
2. show that the **confidence interval** of the difference stays below δ.

If the interval is too wide to decide, the verdict is *inconclusive*, never
*supported*. [HEUR-001](../claims/HEUR-001.md) applies this rule, with an
example of each outcome, and `poker_claims_lab.noninferiority` implements it
([non-inferiority](GLOSSARY.md#non-inferiority), equivalence by two one-sided tests, cluster-robust
[standard errors](GLOSSARY.md#standard-error), [power](GLOSSARY.md#power)).

## 4. Kinds of evidence

| kind | what it is | what must be reported |
| --- | --- | --- |
| **Formal** | exact computation in a model small enough to solve ([Kuhn poker](GLOSSARY.md#kuhn-poker), one-street toy games, closed-form EV), or a proof written in the sheet | the model and every assumption |
| **Simulation** | seeded [Monte Carlo](GLOSSARY.md#monte-carlo) | the seed, the [sample size](GLOSSARY.md#sample) and the standard error |
| **Empirical** | hand-history data | source and licence, anonymisation, a [pre-registered](GLOSSARY.md#pre-registration) hypothesis and analysis, a [hold-out](GLOSSARY.md#hold-out) sample not used to form the hypothesis, effect sizes with confidence intervals (not only p-values) |

Every piece of evidence is a file in this repository (`examples/`, `tests/`,
or a notebook) and is listed in the sheet's `evidence` field. CI checks that
those paths exist and runs every example.

### Pre-registration (empirical studies)

Before opening real data, write down and commit: the hypothesis, the
population, the metric and its units, the analysis, the margin or threshold
that decides the verdict, and how the data is split into a development set
and a hold-out set. [PREREGISTRATION_TEMPLATE.md](PREREGISTRATION_TEMPLATE.md)
lists every item. Changing any of these after seeing the results turns the
study into an exploration, which can suggest a hypothesis but cannot test it.

## 5. Review

`review` tracks independent review:

```mermaid
stateDiagram-v2
    [*] --> unreviewed: sheet written
    unreviewed --> in_review: a pull request discusses it
    in_review --> reviewed: another contributor re-runs the evidence and agrees
    reviewed --> in_review: new evidence or a challenge
```

* `unreviewed`: written by one contributor, nobody else has checked it.
* `in-review`: an open pull request discusses it.
* `reviewed`: at least one contributor who did not write the sheet has
  re-run the evidence and agrees with the verdict, recorded in the pull
  request.

All sheets start `unreviewed`. A sheet's verdict can always be reopened by a
pull request bringing new evidence.

## 6. Editorial line

> A claim is not a proof.
> A solver output is not a universal truth.
> An intuition is not a substitute for evidence.

The goal is to replace authority with evidence, not to install a new
authority. Sheets use neutral language, state their own limits, and never
identify, rate or guess the motives of the people or organisations whose
teaching may have inspired a hypothesis. The full rules and the review
checklist are in [EDITORIAL_POLICY.md](EDITORIAL_POLICY.md).

## Glossary

| term | meaning |
| --- | --- |
| [**EV**](GLOSSARY.md#expected-value) (expected value) | the average result of a decision if it were repeated many times, in chips or big blinds |
| [**equity**](GLOSSARY.md#equity) | the share of the pot a hand would win on average if all cards were dealt with no more betting |
| [**range**](GLOSSARY.md#range) | the set of hands a player can hold in a given situation, with their probabilities |
| [**best response**](GLOSSARY.md#best-response) | the strategy that earns the most against one fixed opponent strategy |
| [**exploitability**](GLOSSARY.md#exploitability) | how much a perfect opponent could win against a strategy, compared with the equilibrium value |
| [**equilibrium**](GLOSSARY.md#nash-equilibrium) (Nash) | a pair of strategies where neither player can gain by changing alone |
| **hold-out sample** | data kept aside and only used once, to test a hypothesis formed on other data |
| [**confidence interval**](GLOSSARY.md#confidence-interval) | a range of values compatible with the data at a stated confidence level (e.g. 95 %) |
| **straw man** | a weakened version of a claim, easier to refute than the real one |
