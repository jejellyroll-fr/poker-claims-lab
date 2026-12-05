# Roadmap

| priority | work item | done when |
| --- | --- | --- |
| P0 | Independent review of the first 13 sheets | every sheet is `reviewed` by someone other than its author. References checked against publisher records: done (2026-12-04) |
| P0 | Formalise the scientific protocol | [docs/PROTOCOL.md](docs/PROTOCOL.md) agreed by reviewers, including the pre-registration format for empirical studies |
| P1 | Best-response and exploitability benchmark | exploitability measured exactly for poker-eval CFR outputs on games larger than Kuhn. River subgame (one street, check/bet, fold/call): done, see [docs/BENCHMARKS.md](docs/BENCHMARKS.md). Still to do: multi-street trees and raises, which need a larger exact checker |
| P1 | Sensitivity of solutions to opponent ranges | GTO-002 extended from the one-street toy game to full solved trees (real-card river subgame: done) |
| P1 | Empirical test of the Pareto claim | STAT-001 measured on anonymised FPDB-3 data: concentration and persistence by stake |
| P1 | Spot-level EV and study priority | STAT-004 (EV concentration across spots, positive and negative parts, pre-registered band) and STAT-005 measured on anonymised hand histories with a pre-registered spot taxonomy and reference policy; learning effects need a controlled study |
| P1 | poker-eval integration | equity backend (done, optional); solver backend for river subgames (done, optional); multi-street experiments; poker-eval's default (sampled) exploitability is a clairvoyant upper bound (poker-eval #579), so they should use `--br-mode exact` where the game can be enumerated (docs/BENCHMARKS.md) |
| P2 | Out-of-sample validation of heuristics | HEUR-001 protocol (margin-based non-inferiority, defined and implemented) run on at least one heuristic, with a pre-registration ([template](docs/PREREGISTRATION_TEMPLATE.md)) and solved spots as the baseline |
| P2 | ICM model benchmark | ICM-001 compared with future-game simulation and with tournament finishing data |
| P2 | NLHE and PLO experiments | equity-realisation study for EQ-001 in both games; COMPLEX-001 winrate dispersion by variant |

Data from real players will only be used anonymised, with the source and its
licence recorded, and with analyses pre-registered before the data is opened.
