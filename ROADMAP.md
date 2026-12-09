# Roadmap

Sixteen claim sheets, each with an explicit quantifier, outcome, evidence
type, maturity and review state (see [docs/PROTOCOL.md](docs/PROTOCOL.md)).
None of them has been independently reviewed yet: the ledger is
[docs/REVIEW_LEDGER.md](docs/REVIEW_LEDGER.md).

| priority | work item | done when |
| --- | --- | --- |
| P0 | Independent mathematical review of all 16 sheets | every sheet is `reviewed` in [the ledger](docs/REVIEW_LEDGER.md) by a person other than its author, against a named commit. References checked against publisher records: done (2026-12-04). Reviewer availability is the dependency; the corpus stays `unreviewed` until then |
| P0 | Formalise the scientific protocol | [docs/PROTOCOL.md](docs/PROTOCOL.md) agreed by reviewers: the four labels (outcome, evidence type, maturity, review), transition rules and the pre-registration format. Written; awaiting independent review |
| P1 | Best-response and exploitability benchmark | exploitability measured exactly for poker-eval CFR outputs on games larger than Kuhn. River subgame (one street, check/bet, fold/call): done, see [docs/BENCHMARKS.md](docs/BENCHMARKS.md). Multi-action and turn-river trees with a raise: now verified exactly on small abstract games (`games.py`, `tests/test_games.py`). Full-tree exact verification is still out of reach |
| P1 | Sensitivity of solutions to opponent ranges | GTO-002 extended from the one-street toy game to full solved trees (real-card river subgame: done) |
| P1 | Cross-validation of the benchmarks | independent oracle agrees exactly with the repository on Kuhn and the polarised river ([docs/CROSSVALIDATION.md](docs/CROSSVALIDATION.md)). OpenSpiel comparison is an optional backend; it ran here on 2026-12-07 with `open_spiel==2.0.2`, every value agreeing to `1e-9` |
| P1 | Empirical test of the Pareto claim | **Blocked on data.** Data contract and preregistration ready ([contract](docs/DATA_CONTRACT.md), [preregistration](docs/preregistrations/STAT-001.md)); needs an authorised dataset and a named principal investigator |
| P1 | Spot-level EV and study priority | **Blocked on data.** Preregistered estimand, band, pooling rule and split fixed ([STAT-004](docs/preregistrations/STAT-004.md), [STAT-005](docs/preregistrations/STAT-005.md)); needs authorised hand histories. Learning effects need a separate controlled study |
| P1 | poker-eval integration | equity backend (done, optional); solver backend for river subgames (done, optional); multi-street experiments; poker-eval's default (sampled) exploitability is a clairvoyant upper bound (poker-eval #579), so they should use `--br-mode exact` where the game can be enumerated ([docs/BENCHMARKS.md](docs/BENCHMARKS.md)) |
| P2 | Out-of-sample validation of heuristics | **Blocked on solved spots.** Rule, margin, negative control and split preregistered ([HEUR-001](docs/preregistrations/HEUR-001.md)); needs a pinned solver run. No hand histories required |
| P2 | ICM model benchmark | ICM-001 compared with future-game simulation and with tournament finishing data |
| P2 | NLHE and PLO experiments | equity-realisation study for EQ-001 in both games; COMPLEX-001 winrate dispersion by variant |
| P2 | Archival release | citation metadata ([CITATION.cff](CITATION.cff)) and the release workflow ([docs/RELEASES.md](docs/RELEASES.md)) exist, and the current release is tagged: [v0.1.3](releases/v0.1.3/RELEASE_NOTES.md) with its [manifest](releases/v0.1.3/manifest.json), which ships inside the tagged tree and is recorded in [releases/registry.json](releases/registry.json); [v0.1.0](releases/v0.1.0/RELEASE_NOTES.md) is kept as the superseded tag whose manifest landed one commit later. A Zenodo DOI is optional and needs maintainer approval; it would not imply peer review |

Data from real players will only be used anonymised, with the source and its
licence recorded, and with analyses pre-registered before the data is opened.
No hand history is stored in this repository.
