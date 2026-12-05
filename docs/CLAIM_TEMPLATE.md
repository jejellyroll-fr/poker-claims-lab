<!--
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
-->

<!--
How to use this template (delete this comment in your sheet):

* Copy it to claims/<ID>.md; the file name must match the id.
* The block between the +++ lines is the sheet's metadata. It stays inside
  an HTML comment so GitHub does not show it as raw text. Run
  `python -m poker_claims_lab render`: it writes a header (title, coloured
  verdict badge, the claim, a summary card) from the metadata. `check` fails
  if you edit the metadata and forget to re-render.
* Editorial policy (docs/EDITORIAL_POLICY.md): no names, links, quotes or
  screenshots identifying who taught the idea, and no "this is commonly
  taught" unless that is itself measured.
* Never read "not significantly different" as "the same": to claim that a
  difference is small, pre-register a margin and show the confidence interval
  stays inside it (docs/PROTOCOL.md section 3, docs/PREREGISTRATION_TEMPLATE.md).

Style guide (see any sheet in claims/ for a worked example):

* Write for a beginner: explain each poker or maths term the first time it
  appears, ideally in the "Words to know" table.
  Maths notions also have an entry in docs/GLOSSARY.md (French:
  docs/GLOSSAIRE.md); `python -m poker_claims_lab link` links their first
  mention to it, and `check` fails if one is mentioned but not linked.
* Every result is backed by maths: state the formula in a $$ ... $$ block,
  explain each symbol in words, and put the derivation in a
  <details><summary>🔎 Proof</summary> ... </details> block so it does not
  interrupt the reading.
* Colour carries meaning, always the same way:
    green  $\color{#1a7f37}{\textsf{...}}$   good for the player / claim holds
    red    $\color{#cf222e}{\textsf{...}}$   bad for the player / claim fails
    orange $\color{#bf8700}{\textsf{...}}$   depends on conditions
  plus the emoji markers ✅ ❌ ⚠️ in tables, so the meaning survives without colour.
* Draw at least one mermaid diagram (how the reasoning goes) and, when there
  are numbers, one chart (xychart-beta, pie). Colour flowchart nodes with
  the classDef lines below, and chart series with plotColorPalette.
* The verdict goes in a GitHub alert box: [!CAUTION] for a counter-example
  or refuted claim, [!WARNING] for conditional, [!NOTE] for open,
  [!TIP] for supported.
* Every number must come from a script in examples/ or a test, and a test
  should assert it (CONTRIBUTING.md).

Mermaid colour classes:

    classDef good fill:#dafbe1,stroke:#1a7f37,color:#0d1117
    classDef bad fill:#ffebe9,stroke:#cf222e,color:#0d1117
    classDef warn fill:#fff8c5,stroke:#bf8700,color:#0d1117
    classDef info fill:#ddf4ff,stroke:#0969da,color:#0d1117
-->

## 💡 In one minute

> [!TIP]
> Three or four short sentences: what the claim says, what the evidence
> shows, and the one idea to remember.

## 📖 Words to know

| word | meaning, in plain terms |
| --- | --- |
| **term** | explanation with a small example |

## 🧮 The maths

The model in words, then the formula:

$$
\text{EV} = \sum_i p_i \, x_i
$$

where $p_i$ is ... and $x_i$ is ...

<details>
<summary>🔎 Proof</summary>

The derivation, step by step.

</details>

## 📊 The evidence

Tables (with ✅ / ❌ markers and coloured key numbers), a diagram and a chart.

## ⚖️ Verdict

> [!NOTE]
> What is established, under which assumptions, and which weaker claim
> survives.

## ❓ Open questions

What would change the verdict.

## 🔁 Reproduce

```bash
python examples/<script>.py
```
