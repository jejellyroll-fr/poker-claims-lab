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
    W --> R["poker_claims_lab render<br/>(builds the header)"]
    R --> C["poker_claims_lab check<br/>python -m pytest"]
    C --> P["Pull request"]
```

The metadata sits in an HTML comment at the top of the sheet, so GitHub
does not show it as raw text. `render` turns it into the coloured header
readers see (title, verdict badge, summary card), and `check` fails if the
header and the metadata disagree.

### French versions

Every sheet has a French version in [`claims/fr/`](claims/fr/README.md).
The English sheet is the reference; the French file holds only what needs
translating (title, claim, scope, method, assumptions, body) plus a
`source` fingerprint of the English sheet it was translated from.

```mermaid
flowchart LR
    E["Edit claims/ID.md<br/>(English)"] --> K{"poker_claims_lab check"}
    K -->|"the English sheet changed<br/>since the translation"| F["Update claims/fr/ID.md<br/>and paste the new source<br/>fingerprint that check prints"]
    F --> R["poker_claims_lab render<br/>(both headers, French index)"]
    K -->|"in step"| R
    classDef warn fill:#fff8c5,stroke:#bf8700,color:#0d1117
    classDef info fill:#ddf4ff,stroke:#0969da,color:#0d1117
    class F warn
    class E,K,R info
```

* Status, review, evidence and references are never translated by hand:
  `render` writes them into the French header from the English metadata.
* Keep the maths, the numbers and the diagrams' structure identical; only
  the words change. Numbers keep the decimal point (0.25) so that they
  match the scripts. `tests/test_sheet_style.py` checks that each French
  sheet has the same maths, mermaid and code blocks as its English original.
* If you cannot write French, edit the English sheet only and say so in the
  pull request: `check` will list the translations to update.

### Glossary links

The glossary ([docs/GLOSSARY.md](docs/GLOSSARY.md), in French
[docs/GLOSSAIRE.md](docs/GLOSSAIRE.md)) explains each mathematical notion
once. Sheets do not re-explain them at length: they link to them.

```mermaid
flowchart LR
    W["Write or edit a sheet"] --> L["poker_claims_lab link<br/>(links the first mention<br/>of each notion)"]
    L --> C["poker_claims_lab check<br/>(fails on a notion<br/>mentioned but not linked)"]
    N["New notion?"] --> G["Add an entry to both glossaries<br/>and a Term to glossary.py"]
    G --> L
    classDef info fill:#ddf4ff,stroke:#0969da,color:#0d1117
    classDef warn fill:#fff8c5,stroke:#bf8700,color:#0d1117
    class W,L,C info
    class N,G warn
```

* `link` only touches prose: maths, diagrams, code, existing links and
  headings are left alone. It prefers the term's row in the "Words to know"
  table, else its first mention.
* Each entry has an anchor shared by both languages
  (`<a id="variance"></a>`), so `GLOSSARY.md#variance` and
  `GLOSSAIRE.md#variance` point to the same notion.
* Adding a glossary link to an English sheet does not mark its French
  translation as out of date.
* The table at the end of each glossary (which sheets use which notion) is
  generated by `render`.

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
poker_claims_lab render  # rebuilds sheet headers after editing metadata
poker_claims_lab link    # links maths notions to the glossary
poker_claims_lab check   # validates every claim sheet
python -m pytest         # models, sheets, examples, editorial checks
```

`python -m poker_claims_lab check` runs the same code; use it when the
environment's scripts directory is not on `PATH`, for example in a job that has
not activated the virtual environment.

Code is standard-library Python 3.11+. Keep models small and readable: the
point is that anyone can audit them. Simulations must take a seed.

By contributing you agree that your contributions are licensed under the
Apache License 2.0.
