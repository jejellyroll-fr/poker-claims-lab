# poker-claims-lab

**From claims to evidence.** poker-claims-lab takes statements about poker
strategy, writes each one as a neutral hypothesis, and tests it: with exact
computation in small games, with closed-form models, with seeded simulations
and, later, with hand-history data.

> A claim is not a proof.
> A solver output is not a universal truth.
> An intuition is not a substitute for evidence.

It does not belong to any school of poker thought. It critiques claims,
never people: no educator, coach, school or organisation is named, rated or
quoted as the source of an idea (see the
[editorial policy](docs/EDITORIAL_POLICY.md)).

## How it works

```mermaid
flowchart LR
    H["Hypothesis<br/><i>'protection bets<br/>are profitable'</i>"] --> S["Claim sheet<br/>claims/EV-002.md<br/>scope · assumptions"]
    S --> E["Evidence<br/>examples/*.py<br/>tests/*.py"]
    E --> V{"Four labels"}
    V --> V1["outcome"]
    V --> V2["evidence type"]
    V --> V3["maturity"]
    V --> V4["review"]
    E -. "CI re-runs every<br/>script on each change" .-> S
```

* A **claim sheet** states the hypothesis, where it applies (*scope*), the
  modelling choices the answer depends on (*assumptions*), and the verdict.
* Every number in a sheet is printed by a script in `examples/` and checked
  by a test, so a sheet cannot drift away from its evidence.
* A **counter-example** breaks an "always" statement but does not prove the
  opposite; each such sheet says which weaker statement survives.

The rules are in [docs/PROTOCOL.md](docs/PROTOCOL.md), which also has a
glossary of the poker and statistics terms used in the sheets.

## The corpus

Each claim has a sheet in [`claims/`](claims) with its hypothesis in its
strongest reasonable form, its scope, every assumption the verdict depends
on, the method, and the scripts and tests that produce the evidence.

> [!TIP]
> 🇫🇷 **Every sheet also exists in French**: see
> [`claims/fr/`](claims/fr/README.md). Each French sheet links to its
> English original and back. The English sheet is the reference: the
> verdict, review state, evidence and references of the French version are
> generated from it, and a test flags any French sheet whose English
> original changed since it was translated.

> [!NOTE]
> 📘 **New to the maths?** The glossary ([English](docs/GLOSSARY.md) ·
> [français](docs/GLOSSAIRE.md)) explains every notion the sheets use, from
> probability and expected value to variance, confidence intervals and
> Nash equilibria, with formulas, poker examples and diagrams. Each sheet
> links the first mention of a notion to its entry.

| id | claim | outcome |
| --- | --- | --- |
| [EV-001](claims/EV-001.md) | A bad price for the opponent makes a bet profitable | 🔴 contradicted |
| [EV-002](claims/EV-002.md) | Protection bets are profitable | 🔴 contradicted |
| [EV-003](claims/EV-003.md) | A bet is pointless if the opponent can call profitably | 🔴 contradicted |
| [EQ-001](claims/EQ-001.md) | Equity determines playability | ⚪ not assessed |
| [GTO-001](claims/GTO-001.md) | GTO maximises winnings | 🟠 conditional |
| [GTO-002](claims/GTO-002.md) | Solver outputs apply to real opponents | 🟠 conditional |
| [GTO-003](claims/GTO-003.md) | Simplified mixed strategies cost nothing | 🟠 conditional |
| [EXP-001](claims/EXP-001.md) | Any deviation from GTO makes you exploitable | 🔴 contradicted |
| [EXP-002](claims/EXP-002.md) | Pooled river folds and earlier decisions | 🔴 contradicted |
| [STAT-001](claims/STAT-001.md) | Pareto concentration of profits shows skill | ⚪ not assessed |
| [STAT-002](claims/STAT-002.md) | A few thousand hands reveal your true winrate | 🟠 conditional |
| [STAT-003](claims/STAT-003.md) | Variance disappears in the long run | 🔴 contradicted |
| [STAT-004](claims/STAT-004.md) | About 20 % of spots generate about 80 % of expected value | ⚪ not assessed |
| [STAT-005](claims/STAT-005.md) | The most common spots hold most of the recoverable EV and should be studied first | ⚪ not assessed · 🔴 study-priority part contradicted |
| [HEUR-001](claims/HEUR-001.md) | Heuristics generalise across spots | ⚪ not assessed |
| [ICM-001](claims/ICM-001.md) | ICM gives the true monetary value of a stack | 🟠 conditional |
| [COMPLEX-001](claims/COMPLEX-001.md) | More complex games give bigger edges | 🔴 contradicted |

What the outcomes mean ([docs/PROTOCOL.md](docs/PROTOCOL.md), section 3):

| outcome | meaning |
| --- | --- |
| 🔴 contradicted | reproducible evidence contradicts the claim as stated; the sheet lists the weaker versions that survive |
| 🟠 conditional | the claim holds only under the assumptions listed in the sheet |
| ⚪ not assessed | not assessed yet: the tooling, the data or the review is still missing |
| 🟣 inconclusive | the evidence gathered can neither support nor contradict the claim |
| 🟢 supported | proof or replicated out-of-sample evidence supports the claim within its scope (none yet at sheet level) |

Every sheet also states its **evidence type** (proof, counter-example,
simulation, empirical), its **maturity** (exploratory, provisional,
established), its **model** and **external** validity, and its **review**
state. A sheet can carry sub-hypotheses with their own outcomes: STAT-005
keeps the 80/20 concentration statement and the study-priority rule apart,
and GTO-002 separates the exact guarantee from the approximate one, the
"most profitable" claim and the multiplayer claim.

Every sheet follows the same layout, written for beginners: the claim, a
one-minute summary, the words to know, the maths (with proofs you can
unfold), the evidence (tables, diagrams, charts), the verdict, and the
commands that reproduce every number.

All sheets are **unreviewed**: written by one contributor, nobody else has
re-run the evidence yet. [The review ledger](docs/REVIEW_LEDGER.md) is the
public record, and its checklist says what a review must cover. Passing the
author's own tests raises a sheet's maturity to *provisional*, never to
*established*; an AI reading a sheet or a second CI run is not an independent
review. Outcomes are open to challenge; see [the protocol](docs/PROTOCOL.md).

## Quick start

Python 3.11 or later, no runtime dependencies (the sheets and the evidence
scripts read TOML with `tomllib`, which arrived in 3.11; the CI runs 3.11,
3.12 and 3.13). On machines where the `python3` on `PATH` is older, name the
interpreter you want.

The install provides the `poker_claims_lab` command in the environment that
received it, so use a virtual environment:

```bash
python3.11 -m venv .venv                  # 3.11, 3.12 or 3.13
source .venv/bin/activate                 # Windows: .venv\Scripts\activate
python -m pip install -e ".[dev]"

poker_claims_lab list      # the corpus, its outcomes and maturity
poker_claims_lab check     # validate every sheet, its translation and the ledger
poker_claims_lab review    # review state, sheet by sheet
poker_claims_lab render    # rebuild each sheet's header from its metadata
poker_claims_lab link      # link maths notions to the glossary
python scripts/regenerate_evidence.py && python scripts/check_evidence.py   # every published number
python scripts/build_site.py --out site   # the static documentation site
python -m pytest                     # models, claims, examples, oracles, properties
python examples/kuhn_gto_vs_best_response.py
```

`python -m poker_claims_lab check` runs the same code; use it when the
environment's scripts directory is not on `PATH`.

## What is inside

| module | used by | what it does |
| --- | --- | --- |
| `ev` | EV-001, EV-002, EV-003 | EV of check vs bet against an explicit range and response; exact value-bet vs call gains |
| `kuhn` | GTO-001, GTO-003, EXP-001, COMPLEX-001 | Kuhn poker: exact values, best responses, exploitability, the equilibrium family |
| `cfr` | benchmark | vanilla CFR (Zinkevich et al., 2007) with exploitability tracking |
| `river` | GTO-002 | polarised bettor vs bluff-catcher, sensitivity to the real bluff share |
| `guarantees` | GTO-002 | what an equilibrium guarantees: security values, NashConv bounds, a three-player counterexample, abstraction and node-locking costs |
| `stats` | STAT-002, STAT-003 | winrate intervals, sample sizes, long-run spread |
| `noninferiority` | HEUR-001 | does a rule generalise? Margin-based non-inferiority and equivalence tests, cluster-robust errors, power |
| `population` | STAT-001 | zero-skill populations: concentration vs persistence |
| `spots` | STAT-004, STAT-005 | spot frequency vs EV impact vs study priority; concentration curves, signed contributions, cluster bootstrap, partition checks, noise |
| `icm` | ICM-001 | Malmuth-Harville ICM, risk premium of an all-in call |
| `equity` | EQ-001 | auditable pure-Python hold'em equity (exact or seeded Monte Carlo) |
| `subgame` | GTO-002, benchmarks | exact one-street river game on real cards: EV, best responses, exploitability, CFR+ |
| `benchmarks` | benchmarks | reference games with closed-form answers, used to check solvers |
| `games` | GTO-002, benchmarks | generic small extensive-form games: multi-action and two-street trees, exact values, legal best responses, NashConv |
| `fpdb` | STAT-001/004/005, HEUR-001 | validates the anonymised export contract on synthetic data only; no real history, no network |

The `examples/` scripts print the numbers quoted in the sheets, and the tests
assert those numbers, so a sheet cannot drift away from its evidence.

## Checking solvers

poker-claims-lab re-checks the strategies a solver returns exactly, instead of
trusting the convergence figures the solver reports about itself. See
[docs/BENCHMARKS.md](docs/BENCHMARKS.md) and `examples/solver_verification.py`.

### What a solver result does and does not say

A solver returns an **equilibrium of the game it was given**, which is
usually a simplified copy of the real game (fewer bet sizes, fixed ranges,
no rake), and it usually stops before reaching an exact equilibrium. So
two distinctions matter whenever a sheet quotes a solver:

* **exact or approximate**: how far the strategy is from an equilibrium,
  measured by a best-response residual (NashConv, or half of it, depending
  on the tool: always state which);
* **abstract or full game**: a guarantee proved in the simplified game
  holds in the real game only if the mapping back is bounded or measured.

Even an exact equilibrium of the real game guarantees a *floor* only in
two-player zero-sum games, and it is not the most profitable play against
a specific opponent. [GTO-002](claims/GTO-002.md) works through each point
on small exact games.

```mermaid
flowchart LR
    R["Real game"] -->|"model +<br/>abstraction"| A["Solver's game"]
    A -->|"finite<br/>iterations"| S["Approximate<br/>equilibrium"]
    S -->|"guarantee holds here,<br/>minus the residual"| A
    S -.->|"guarantee in the real game<br/>only with a bound or a check"| R
```

### Optional: poker-eval

[poker-eval](https://github.com/jejellyroll-fr/poker-eval) serves two optional
backends:

* equity (`poker_claims_lab.backends.pokereval_backend`, Python bindings),
  cross-checked against the pure-Python engine when installed;
* CFR solver (`poker_claims_lab.backends.pokereval_solver`), which runs
  `pe-preflop-solve` found through `POKER_EVAL_TOOLS`. Its recorded outputs
  live in `data/pokereval/`, so CI re-checks them without poker-eval.

poker-eval is GPL-3.0-or-later; poker-claims-lab (Apache-2.0) never bundles
it: it imports the bindings or runs the solver only when those backends are
used.

## Evidence you can trace

Every computed number in the sheets is declared in
[`results/manifest.toml`](results/manifest.toml) with its inputs, units, seed,
method, backend and a numerical tolerance, and regenerated by
`python scripts/regenerate_evidence.py` into
[`results/evidence.jsonl`](results/evidence.jsonl).
`python scripts/check_evidence.py` re-runs every experiment and fails if a
recomputed value differs from the manifest or from the committed evidence, or
if a rounded number quoted in an English or French sheet is no longer there.

That guarantees each listed number is reproducible from a declared command
and its inputs, and that hand-editing a published number fails the checks. It
does *not* guarantee that the experiment is the right one, that its model is
valid, that no number is hard-coded in prose the manifest does not cover, or
that any claim is true. Modelling assumptions are listed under
`[[illustrative]]`; results that cannot be recomputed here (the recorded
poker-eval fixtures) are listed under `[[untraced]]` with the test that covers
them.

Independent checks of the mathematics live in `tests/test_oracles.py` (values
derived by hand or by brute force, never through the function under test),
`tests/test_properties.py` (invariants under seeded random inputs) and
`scripts/mutation_check.py` (deliberate formula mutations the suite must
catch). [docs/COVERAGE_MATRIX.md](docs/COVERAGE_MATRIX.md) maps each critical
formula to its oracle and reports the surviving mutants.

## Review

[docs/REVIEW_LEDGER.md](docs/REVIEW_LEDGER.md) lists every sheet with its
reviewer, the reviewed commit, the evidence of the review and the resulting
state, plus the eleven-point checklist a review must cover (quantifier,
strongest form, counter-example validity, derivation, model scope, external
validity, evidence type, reproducibility, alternative explanations,
translation fidelity, editorial policy). `check` fails if a sheet is missing
from the ledger or claims to be `reviewed` without a record.

The corpus is **not** independently reviewed. That needs people with the
relevant mathematical and statistical expertise; until they are found, the
ledger stays honest about it.

## Documentation site

`python scripts/build_site.py --out site` builds a static, mobile-friendly
bilingual site from the canonical sheets: one page per claim and language,
the glossary, the protocol, the review state of every sheet, and three
interactive calculators (EV-003, STAT-002, STAT-005) whose formulas are
checked against Python fixtures at build time. The calculators are
illustrative toys, not validated empirical claims, and the site offers no
live-play decision assistance. A CI lane rebuilds it from the sheets and
deploys it to <https://jejellyroll-fr.github.io/poker-claims-lab/>. See
[docs/SITE.md](docs/SITE.md).

## Citing and releases

[CITATION.cff](CITATION.cff) holds the citation metadata, and
[docs/RELEASES.md](docs/RELEASES.md) defines the research-release workflow:
release criteria, the archive manifest (commit, claim and sub-hypothesis
outcomes, review states, environment, seeds, permitted data references,
generated results), release notes for changed conclusions, and the rule that
private hand histories never enter an archive. A Zenodo DOI is optional, needs
maintainer approval, and would not imply peer review.

## Empirical work is blocked on data

The empirical claims (STAT-001, STAT-004, STAT-005, HEUR-001) are **blocked on
data, not on code**: the export contract ([docs/DATA_CONTRACT.md](docs/DATA_CONTRACT.md)),
a versioned preregistration per study ([docs/preregistrations/](docs/preregistrations))
and a synthetic-only validator (`poker_claims_lab.fpdb`) exist, but no
authorised dataset does, and no real hand history is in this repository. Their
outcomes stay *not assessed* until a preregistration is registered and the
analysis is run.

## Roadmap

See [ROADMAP.md](ROADMAP.md). The poker-eval integration covers equity and
river subgames; FPDB-3 (hand-history data) and FPDB-new (visual analysis) are
planned, not built.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). New claims, counter-arguments to
existing verdicts and independent reviews are all welcome.

## Licence

Apache License 2.0, see [LICENSE](LICENSE).
