# Contributing

Thank you for helping to turn poker claims into evidence. You do not need to
be a poker professional or a mathematician: re-running a script and saying
"I get the same numbers" is already a useful review.

## Ways to contribute

```mermaid
flowchart TD
    START([You want to help]) --> Q{What do you have?}
    Q -- "time to check<br/>someone else's work" --> R["Review a sheet<br/>(issue form)"]
    Q -- "doubts about<br/>a verdict" --> C["Challenge a verdict<br/>(issue form + evidence)"]
    Q -- "a statement worth<br/>testing" --> P["Propose a claim<br/>(issue form or pull request)"]
    R --> PR[Pull request]
    C --> PR
    P --> PR
    PR --> CHK{"CI green and<br/>editorial checklist ok?"}
    CHK -- yes --> M[Merged]
    CHK -- no --> FIX[Fix and push again] --> CHK
```

Each of these starts with an issue form ("New issue" on GitHub):

* **Review a sheet.** Re-run its evidence, check its assumptions and
  references, and report it with the *Review a sheet* form. A sheet
  becomes `reviewed` once someone other than its author has done this.
* **Challenge a verdict.** Use the *Challenge a verdict* form, with new
  evidence: a counter-example to a `counterexample` sheet's surviving claim,
  a model that breaks a `conditional` verdict's assumptions, data. A pull
  request with the evidence is even better.
* **Propose a claim.** Use the *Propose a claim* form, or go straight to a
  pull request: copy [docs/CLAIM_TEMPLATE.md](docs/CLAIM_TEMPLATE.md) to
  `claims/<ID>.md`, write the claim as a neutral hypothesis in its strongest
  reasonable form, and add the evidence. `open` is a fine starting status.
  The comment inside the template explains the layout every sheet follows.

How a new sheet goes from idea to pull request:

```mermaid
flowchart LR
    T["Copy<br/>docs/CLAIM_TEMPLATE.md"] --> M["Fill the metadata<br/>(between the +++ lines)"]
    M --> W["Write the body:<br/>summary, maths, evidence,<br/>diagrams, verdict"]
    W --> R["python -m poker_claims_lab render<br/>(builds the header)"]
    R --> C["python -m poker_claims_lab check<br/>python -m pytest"]
    C --> P["Pull request"]
```

The metadata sits in an HTML comment at the top of the sheet, so GitHub
does not show it as raw text. `render` turns it into the coloured header
readers see (title, verdict badge, summary card), and `check` fails if the
header and the metadata disagree.

## Rules for sheets

* Follow [docs/PROTOCOL.md](docs/PROTOCOL.md).
* Follow the [editorial policy](docs/EDITORIAL_POLICY.md): critique claims,
  never people. Do not name, link, quote or show the educators, coaches,
  schools, channels or organisations whose teaching inspired a hypothesis,
  and do not rate anyone or guess their motives. Scientific papers,
  datasets and software the work relies on are still cited in full.
* Every number quoted in a sheet must come from a script in `examples/` or a
  test, and a test should assert it.
* State the assumptions the verdict depends on, including the convenient ones.
* Write for a beginner: explain each technical term the first time it
  appears, and add a diagram or a table when it makes the argument easier to
  follow. GitHub renders [mermaid](https://mermaid.js.org/) diagrams written
  in a ` ```mermaid ` block.
* Back each result with its maths: the formula in a ` ```math ` block, each
  symbol explained in words, the proof in a collapsible `<details>` block.
  `tests/test_sheet_style.py` checks the GitHub-specific pitfalls (inline
  maths that GitHub's Markdown would break, missing sections, a verdict box
  that does not match the status).

## Editorial review

Every pull request is checked against the
[editorial review checklist](docs/EDITORIAL_POLICY.md#editorial-review-checklist),
which is also in the pull-request template. `tests/test_editorial.py` catches
links to video and social-media platforms automatically, but it cannot
recognise a name or a paraphrased quote, so a person always checks too.

Removing something from a file does not erase it from Git history, from
GitHub's edit history or from copies made elsewhere. Do not publish
identifying material in the first place. Rewriting history is never part of
a routine pull request.

## Development

```bash
python -m pip install -e ".[dev]"
python -m poker_claims_lab render  # rebuilds sheet headers after editing metadata
python -m poker_claims_lab check   # validates every claim sheet
python -m pytest                   # models, sheets, examples, editorial checks
```

Code is standard-library Python 3.11+. Keep models small and readable: the
point is that anyone can audit them. Simulations must take a seed.

By contributing you agree that your contributions are licensed under the
Apache License 2.0.
