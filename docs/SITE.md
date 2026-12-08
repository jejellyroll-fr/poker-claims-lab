# The generated site

`scripts/build_site.py` turns the repository into a static, bilingual site.
Nothing is authored twice: the pages are generated from the claim sheets,
their French translations, the glossaries, the protocol, the editorial
policy, the benchmarks, the references and the review ledger.

```bash
python scripts/build_site.py --out site
```

The output is plain files: open `site/index.html` in a browser, or serve the
folder with any static file server. There is no build step beyond that
command, no JavaScript framework, no external font, script or stylesheet, and
no network access at build time or when reading a page.

The generator only writes files. Publishing them is a separate, deliberate
step, done by [`.github/workflows/pages.yml`](../.github/workflows/pages.yml):
on a push to `main` that touches the sheets, the documents or the generator,
it runs `tests/test_site.py` and `tests/test_translations.py` (every relative
link and anchor, and translation staleness), builds the site and deploys it to
GitHub Pages at <https://jejellyroll-fr.github.io/poker-claims-lab/>. The lane
can also be started by hand with `workflow_dispatch`.

The repository's Pages source must be set to **GitHub Actions** once, in
Settings → Pages; without that, the deploy step has nowhere to publish.

## What the pages show

| page | contents |
| --- | --- |
| `index.html` | language chooser |
| `en/index.html`, `fr/index.html` | every claim with its outcome and review state, and what the outcomes mean |
| `en/<ID>.html`, `fr/<ID>.html` | one page per claim and language: outcome, review state, evidence types, maturity, model and external validity, scope, quantifier, strongest and weaker forms, assumptions, sub-hypotheses, the full argument, and links to the review ledger and the challenge issue form |
| `en/glossary.html`, `fr/glossaire.html` | the two glossaries, with the list of sheets that use each notion |
| `en/protocol.html`, `en/editorial-policy.html`, `en/benchmarks.html`, `en/references.html`, `en/review-ledger.html`, `en/preregistration.html`, `en/claim-template.html`, `en/data-contract.html` | the repository documents, in English |
| `en/preregistrations/index.html`, `en/preregistrations/<ID>.html` | the four study designs the protocol links to, each with its registration state |
| `assets/fixtures.json`, `assets/calc.js` | reference values and the calculator formulas |

URLs are stable: a claim keeps `en/EV-003.html` and `fr/EV-003.html`.

The outcome, evidence type, maturity, validity and review state always come
from the claim sheet through `poker_claims_lab.claims`, and the labels come
from `poker_claims_lab.render.TEXT`, so a page cannot disagree with its sheet.
The review state is deliberately prominent: **no sheet has been independently
reviewed yet**, and every page says so.

## The three calculators

Three claim pages (EV-003, STAT-005, STAT-002) embed a small calculator:

* EV-003: the bet's gain over checking, the opponent's call gain over folding,
  and the equity window where both are positive;
* STAT-005: impact = frequency × loss, and study priority = impact ×
  recoverable share / study hours;
* STAT-002: the 95 % winrate interval and the hands needed for a given
  precision.

They are **illustrative toy calculations**, not validated empirical claims,
and they must not be used as in-play decision assistance; both warnings are on
every calculator. Their formulas live in `assets/calc.js` and their reference
values in `assets/fixtures.json`, computed by `poker_claims_lab.ev`,
`poker_claims_lab.spots` and `poker_claims_lab.stats`. Each page checks its own
results against those fixtures when it loads and says so if they disagree;
`tests/test_site.py` checks them independently, including by executing the
JavaScript with Node when it is installed, over typical and boundary inputs
(equity 0.9999, zero frequency, a pot of 1 against a bet of 1000).

## Accessibility

* Semantic HTML (`header`, `nav`, `main`, `footer`, `table`, `dl`, `aside`),
  one `h1` per page, a skip link, and a `lang` attribute on every page.
* Every calculator control has a visible `<label for=…>` and an
  `aria-describedby` help line; results are `<output aria-live="polite">`.
* Charts written in mermaid `xychart-beta` become an HTML data table with a
  caption; flowcharts become an ordered list of steps ("A → B (label)"). The
  mermaid source stays available in a collapsible block. No reader needs a
  diagram renderer.
* Maths is converted to readable Unicode text inside `<pre class="math">` or
  `<code class="math">`, with the LaTeX source in a collapsible block. There is
  no MathJax or KaTeX dependency, so equations work offline and with a screen
  reader.
* Contrast is checked by using dark text on light backgrounds (and light on
  dark under `prefers-color-scheme: dark`), and colour never carries meaning
  alone: coloured numbers also carry signs, and outcomes also carry words.
* Layout is a single column that reflows on narrow screens; tables scroll
  horizontally rather than overflowing the page.

## Known conversion limits

The Markdown converter is a documented subset, not a full implementation:

* Headings, paragraphs, lists (including task lists), tables, blockquotes,
  GitHub alerts, `<details>` blocks, fenced blocks, links, images (shown as
  their alt text) and inline emphasis, code and maths are supported.
* Code, templates and other repository files outside the documentation set are
  linked where they live on GitHub (for example `src/poker_claims_lab/spots.py`).
  A path that is not in the repository at all (the external `data/pokereval`
  tool) is shown as plain text with a note, and the build prints a warning
  naming the page; that warning is the only one left.
* The site index replaces `README.md`, so links written for GitHub's README
  anchors point at the index page without the fragment.
* Mermaid diagrams that are neither flowcharts nor xycharts are shown only as
  their source, in a collapsible block.

`site/` is generated output. It is not required by the tests (they build into a
temporary directory), and it can be regenerated at any time. The published
site is rebuilt from the repository on every change to the sheets or the
generator, so it never lags the claims it describes.
