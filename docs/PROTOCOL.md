# Scientific protocol

poker-claims-lab examines **claims**, not people. A claim is a statement about
poker strategy that circulates in books, courses, forums, videos or solver
outputs. Each claim gets one sheet in [`claims/`](../claims), and every
verdict must be reproducible by anyone with this repository.

## 1. Stating the claim

* Quote or paraphrase the claim in its **strongest common form**. A claim
  that is only refuted in a straw-man wording has not been refuted.
* If the claim is commonly stated universally ("always", "any", "never"),
  test that universal form *and* say which weaker form survives.
* Name the sources the claim comes from only as references; never attribute
  intent or incompetence to anyone.

## 2. Scope and assumptions

Every sheet lists:

* **scope**: game, street, format, stack depths, population.
* **assumptions**: every modelling choice that the verdict depends on
  (e.g. "the hand is checked down if hero checks", "results are independent
  across hands", "ICM finish probabilities are proportional to chips").

A verdict is only valid inside its scope and under its assumptions. Changing
an assumption is a new experiment, not a refutation.

## 3. Verdicts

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

## 4. Kinds of evidence

* **Formal**: exact computation in a model small enough to solve (Kuhn poker,
  one-street toy games, closed-form EV), or a proof written in the sheet.
* **Simulation**: seeded Monte Carlo. The seed, sample size and standard
  error must be reported.
* **Empirical**: hand-history data. Required: data source and licence,
  anonymisation, pre-registered hypothesis and analysis, a hold-out sample
  that was not used to form the hypothesis, and effect sizes with
  confidence intervals, not only p-values.

Every piece of evidence is a file in this repository (`examples/`, `tests/`,
or a notebook) and is listed in the sheet's `evidence` field. CI checks that
those paths exist and runs every example.

## 5. Review

`review` tracks independent review:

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
authority. Sheets use neutral language and state their own limits.
