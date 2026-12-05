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
    E --> V{"Verdict"}
    V --> V1[open]
    V --> V2[conditional]
    V --> V3[counter-example]
    V --> V4[supported / refuted]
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

| id | claim | status |
| --- | --- | --- |
| [EV-001](claims/EV-001.md) | A bad price for the opponent makes a bet profitable | 🔴 counter-example |
| [EV-002](claims/EV-002.md) | Protection bets are profitable | 🔴 counter-example |
| [EV-003](claims/EV-003.md) | A bet is pointless if the opponent can call profitably | 🔴 counter-example |
| [EQ-001](claims/EQ-001.md) | Equity determines playability | ⚪ open |
| [GTO-001](claims/GTO-001.md) | GTO maximises winnings | 🟠 conditional |
| [GTO-002](claims/GTO-002.md) | Solver outputs apply to real opponents | 🟠 conditional |
| [GTO-003](claims/GTO-003.md) | Simplified mixed strategies cost nothing | 🟠 conditional |
| [EXP-001](claims/EXP-001.md) | Any deviation from GTO makes you exploitable | 🔴 counter-example |
| [STAT-001](claims/STAT-001.md) | Pareto concentration of profits shows skill | ⚪ open |
| [STAT-002](claims/STAT-002.md) | A few thousand hands reveal your true winrate | 🟠 conditional |
| [STAT-003](claims/STAT-003.md) | Variance disappears in the long run | 🔴 counter-example |
| [STAT-004](claims/STAT-004.md) | About 20 % of spots generate about 80 % of expected value | ⚪ open |
| [STAT-005](claims/STAT-005.md) | The most common spots hold most of the recoverable EV and should be studied first | ⚪ open |
| [HEUR-001](claims/HEUR-001.md) | Heuristics generalise across spots | ⚪ open |
| [ICM-001](claims/ICM-001.md) | ICM gives the true monetary value of a stack | 🟠 conditional |
| [COMPLEX-001](claims/COMPLEX-001.md) | More complex games give bigger edges | 🔴 counter-example |

What the verdicts mean:

| verdict | meaning |
| --- | --- |
| 🔴 counter-example | a reproducible counter-example refutes the claim as stated; a weaker version may survive |
| 🟠 conditional | the claim holds only under the assumptions listed in the sheet |
| ⚪ open | not assessed yet: the tooling or the data is still missing |
| 🟢 supported | proof or replicated evidence supports the claim within its scope (none yet) |

Every sheet follows the same layout, written for beginners: the claim, a
one-minute summary, the words to know, the maths (with proofs you can
unfold), the evidence (tables, diagrams, charts), the verdict, and the
commands that reproduce every number.

All sheets are **unreviewed**: written by one contributor, not yet checked by
another. Verdicts are open to challenge; see [the protocol](docs/PROTOCOL.md).

## Quick start

Python 3.11 or later, no runtime dependencies.

```bash
python -m pip install -e ".[dev]"
python -m poker_claims_lab list      # the corpus and its statuses
python -m poker_claims_lab check     # validate every claim sheet
python -m poker_claims_lab render    # rebuild each sheet's header from its metadata
python -m poker_claims_lab link      # link maths notions to the glossary
python -m pytest                  # models, claims and examples
python examples/kuhn_gto_vs_best_response.py
```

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

## Roadmap

See [ROADMAP.md](ROADMAP.md). The poker-eval integration covers equity and
river subgames; FPDB-3 (hand-history data) and FPDB-new (visual analysis) are
planned, not built.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). New claims, counter-arguments to
existing verdicts and independent reviews are all welcome.

## Licence

Apache License 2.0, see [LICENSE](LICENSE).
