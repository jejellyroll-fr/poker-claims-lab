# Scientific protocol

This page explains how poker-claims-lab turns a poker statement into a
verdict that anyone can check. No prior knowledge of statistics or game
theory is needed to follow it; technical words are explained in the
[glossary](#glossary) at the end.

## The idea in one picture

```mermaid
flowchart LR
    A["A statement about poker<br/><i>'protection bets are profitable'</i>"] --> B["1. Write it as a<br/>neutral hypothesis"]
    B --> C["2. Fix the scope,<br/>the quantifier and the<br/>assumptions"]
    C --> D["3. Test it<br/>(maths, simulation, data)"]
    D --> E["4. Label the result:<br/>outcome · evidence type<br/>maturity"]
    E --> F["5. Someone else re-runs it<br/>(review ledger)"]
    F -. new evidence .-> D
```

Each statement gets one **claim sheet** in [`claims/`](../claims). The sheet
holds the hypothesis, its limits, the labels, and links to the scripts and
tests that produce every number. Because those scripts run in CI, a sheet
cannot quietly drift away from its evidence.

poker-claims-lab examines **claims, not people**. The
[editorial policy](EDITORIAL_POLICY.md) explains what that means in practice.

## 1. Stating the claim

* Write the claim as a **neutral, stand-alone hypothesis**: a sentence that
  can be true or false, such as "if the opponent can call profitably, the
  bet is pointless".
* Test its **strongest reasonable form** (`strongest_form`). If you only
  refute a weak, badly worded version (a *straw man*), you have not refuted
  anything.
* Say what **logical form** the hypothesis has (`quantifier`); it decides
  what a counter-example can prove (section 3).
* If the statement is universal ("always", "any", "never"), test that
  universal form *and* list the weaker forms that survive (`weaker_forms`).
  One counter-example is enough to break "always"; it does not prove "never".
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

## 3. Four labels, never one

Older versions of this repository had a single `status` field that mixed
what the evidence says, what kind of evidence it is and how far the work had
got. Schema 2 keeps them apart (issue #19):

```mermaid
flowchart TD
    H["Hypothesis"] --> Q["quantifier<br/>universal · existential<br/>prevalence · comparative<br/>methodological"]
    Q --> T["evidence_types<br/>proof · counter-example<br/>simulation · empirical"]
    T --> O["outcome<br/>supported · contradicted<br/>conditional · inconclusive<br/>not assessed"]
    O --> M["maturity<br/>exploratory · provisional<br/>established · deprecated"]
    O --> R["review<br/>unreviewed · in review · reviewed"]
    M --> V["model_validity<br/>exact · approximate · simulated · mixed"]
    M --> X["external_validity<br/>untested · argued · tested"]
```

### 3.1 The quantifier: what a counter-example can prove

| quantifier | the hypothesis says | refuted by |
| --- | --- | --- |
| `universal` | "every case in scope" (always, any, never) | one counter-example |
| `existential` | "at least one case" | a proof that none exists |
| `prevalence` | "about X % of a population" | data on that population, not an example |
| `comparative` | "X is better/greater than Y" | a pair of cases where the order reverses, or data |
| `methodological` | "this is how to study or measure it" | a demonstration that the method does not measure what it claims |

A counterexample sheet must always list the weaker forms that survive
(`weaker_forms`) or say, with a reason, that none were identified.

### 3.2 The outcome: what the evidence says

| outcome | meaning | minimum evidence (`evidence_types`) |
| --- | --- | --- |
| `supported` | proof or replicated out-of-sample evidence supports the claim in scope | `proof` or `empirical` |
| `contradicted` | reproducible evidence contradicts the claim as stated, in its scope | `counterexample` or `proof` |
| `conditional` | holds only under the listed assumptions, false outside them | any of the four kinds |
| `inconclusive` | the evidence gathered can neither support nor contradict it | any of the four kinds |
| `not-assessed` | not assessed yet: tooling, data or review still missing | none: `evidence_types` is empty |

Two rules follow from this and are enforced by tests:

* a `universal` claim cannot be `contradicted` without a `counterexample`;
* a `prevalence` claim cannot be settled by proof or simulation alone: it
  needs `empirical` evidence, which needs `external_validity = "tested"`.

A single counter-example refutes a universal claim; it does **not** show
that the opposite is true. `contradicted` sheets must say which weaker claim
survives.

### 3.3 The evidence type: what kind of proof this is

| kind | what it is | what must be reported |
| --- | --- | --- |
| `proof` | a derivation written in the sheet, or an exact computation on a model small enough to solve | the model and every assumption; units |
| `counterexample` | one concrete, reproducible case that contradicts the statement | the case, the parameters, the script or test |
| `simulation` | seeded [Monte Carlo](GLOSSARY.md#monte-carlo) | the seed, the [sample](GLOSSARY.md#sample) size and the standard error |
| `empirical` | hand-history data | source and licence, anonymisation, a [pre-registered](GLOSSARY.md#pre-registration) hypothesis and analysis, a [hold-out](GLOSSARY.md#hold-out) sample, effect sizes with [confidence intervals](GLOSSARY.md#confidence-interval) |

A simulation is not a proof of a general statement, and a synthetic example
is not an empirical result. When a sheet rests on several kinds, it lists
all of them.

### 3.4 Maturity and validity

`maturity` says how far the work has got: `exploratory` (question or tooling
still being set up), `provisional` (argument complete, no independent review),
`established` (checked by an independent reviewer against a recorded
revision), `deprecated` (superseded). Passing the author's own tests raises
a sheet to `provisional`, never to `established`.

Two validity fields keep the model and the world apart:

* `model_validity`: `exact`, `approximate` (closed-form or asymptotic),
  `simulated` (Monte Carlo only) or `mixed`;
* `external_validity`: `untested`, `argued` (from the model), or `tested`
  out-of-sample on real, anonymised data.

A claim about real players that has only been tested on a toy model is
`untested` externally, whatever its outcome.

### 3.5 Sub-hypotheses

A sheet can carry several propositions that must not be merged into one
verdict. Each has its own id, statement, quantifier, outcome and evidence
types, and is shown as a table in the sheet's header:

* [STAT-005](../claims/STAT-005.md) separates the empirical [80/20](GLOSSARY.md#pareto) concentration statement (not assessed) from the study-priority rule
  (contradicted by arithmetic);
* [GTO-002](../claims/GTO-002.md) separates the exact-equilibrium guarantee,
  the approximate-equilibrium bound, the "most profitable" claim and the
  multiplayer claim.

### 3.6 Transitions

A label may only improve when the evidence it rests on changed. The tests
call `claims.transition_problems` with the old and new revision:

* removing an evidence path is a regression;
* changing the outcome without changing `evidence` or `evidence_types` is
  rejected;
* `review` cannot jump from `unreviewed` to `reviewed` without an
  `in-review` step and a ledger row;
* `maturity` cannot jump from `exploratory` to `established`.

### 3.7 "Not significant" is not "equal"

A frequent mistake is to read a non-significant difference as proof that two
things are the same. A small study almost never finds a significant
difference, even when a large one exists. To claim that a difference is
**small enough not to matter**, a sheet must:

1. fix in advance a **margin** δ: the largest difference that would not
   matter in practice, in explicit units (e.g. 0.1 bb per decision);
2. show that the **confidence interval** of the difference stays below δ.

If the interval is too wide to decide, the outcome is *inconclusive*, never
*supported*. [HEUR-001](../claims/HEUR-001.md) applies this rule, with an
example of each outcome, and `poker_claims_lab.noninferiority` implements it
([non-inferiority](GLOSSARY.md#non-inferiority), equivalence by two one-sided tests, cluster-robust
[standard errors](GLOSSARY.md#standard-error), [power](GLOSSARY.md#power), and paired or
small-cluster designs).

## 4. Pre-registration (empirical studies)

Before opening real data, write down and commit: the hypothesis, the
population, the metric and its units, the analysis, the margin or threshold
that decides the verdict, and how the data is split into a development set
and a hold-out set. [PREREGISTRATION_TEMPLATE.md](PREREGISTRATION_TEMPLATE.md)
lists every item; the four studies that are waiting for authorised data have
drafts in [`docs/preregistrations/`](preregistrations), and the export format
they expect is in [DATA_CONTRACT.md](DATA_CONTRACT.md).

Changing any of these after seeing the results turns the study into an
exploration, which can suggest a hypothesis but cannot test it.

## 5. Review

`review` tracks independent review, and [REVIEW_LEDGER.md](REVIEW_LEDGER.md)
is the public record: one row per sheet, with the reviewer, the commit that
was reviewed and the evidence of the review.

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
  re-run the evidence and agrees with the verdict, recorded in the ledger
  with a commit and a link to the findings.

An AI reading the sheet, a second run of the same CI, or the author
re-reading their own work is **not** an independent review: it does not
raise `maturity` above `provisional` and it never changes `review`.

All sheets start `unreviewed`. A sheet's outcome can always be reopened by a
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
