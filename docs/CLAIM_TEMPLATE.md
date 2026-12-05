+++
id = "XXX-000"
title = "Short title"
claim = "The hypothesis, as a neutral stand-alone sentence, in its strongest reasonable form."
status = "open"            # open | conditional | counterexample | supported | refuted
review = "unreviewed"      # unreviewed | in-review | reviewed
scope = "Game, street, format, stack depth, population."
assumptions = [
  "Every modelling choice the verdict depends on.",
]
method = "How the claim is tested: model, simulation, data."
evidence = []              # paths to scripts/tests in this repository
references = []            # keys from docs/REFERENCES.md
+++

<!--
How to use this template (delete this comment in your sheet):

* Copy it to claims/<ID>.md; the file name must match the id.
* The block between the +++ lines is checked by `python -m poker_claims_lab check`.
* Write for a beginner: explain each poker or maths term the first time it
  appears, and add a small diagram (mermaid) or table when it helps.
* Editorial policy (docs/EDITORIAL_POLICY.md): no names, links, quotes or
  screenshots identifying who taught the idea, and no "this is commonly
  taught" unless that is itself measured.
* Never read "not significantly different" as "the same": to claim that a
  difference is small, pre-register a margin and show the confidence interval
  stays inside it (docs/PROTOCOL.md section 3, docs/PREREGISTRATION_TEMPLATE.md).
-->

## Claim

The hypothesis in plain words. State that it is an independently formulated
hypothesis, not a quotation or an assessment of any particular speaker.

## In plain words

What the question means for someone new to poker or to the maths, with a
small example.

## Analysis

The argument, with the numbers produced by the evidence. A diagram or a table
usually helps.

## Verdict

What is established, under which assumptions, and which weaker claim survives.

## Open questions

What would change the verdict.
