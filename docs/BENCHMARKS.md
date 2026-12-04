# Solver benchmarks

> A solver output is not a universal truth.

poker-claims-lab does not take a solver's word for its own convergence. It
re-checks the strategies a solver returns **exactly**, on games small enough
to compute best responses without sampling.

## Reference game: polarised river

`poker_claims_lab.benchmarks.POLAR_RIVER`: board As 7d 4c 2h Ks, pot 10,
one bet size of 10, no raises.

* bettor: 3 combos of trip aces (AhAd, AhAc, AdAc) and 6 missed hands
  (6h5h, 6d5d, 6c5c, 6s5s, 9h8h, 9d8d);
* caller: 3 combos of top pair (KhQh, KdQd, KcQc), which beat the missed
  hands and lose to trips. No card in one range blocks the other.

Closed form (`poker_claims_lab.river`): bet all value, bluff with 1.5 of the 6
air combos (bluffs = 1/3 of the betting range), call 50 %. The air combos are
strategically identical, so only their total bluffing is determined.

The exact model is `poker_claims_lab.subgame.RiverGame`: exact EV, best
responses and exploitability (half the NashConv, chips per hand), plus a
CFR+ solver. Its CFR+ reaches 1.500 bluff combos and 50.0 % calls with an
exact exploitability of 0.0004 chips/hand after 2,000 iterations.

## poker-eval `pe-preflop-solve` (sampled external MCCFR)

Outputs stored in [`data/pokereval/`](../data/pokereval), with the command,
date and poker-eval revision in each file's header. Recorded with
`scripts/record_pokereval_fixtures.py`; re-checked by
`examples/solver_verification.py` and `tests/test_subgame.py`.

| iterations | seed | bluff combos | call | exact exploitability | exploitability reported by the solver |
| --- | --- | --- | --- | --- | --- |
| 2,000 | 1 | 1.249 | 0.593 | 0.2944 | 6.172 |
| 2,000 | 2 | 1.130 | 0.551 | 0.2911 | 6.406 |
| 20,000 | 1 | 1.537 | 0.497 | 0.0339 | 5.508 |
| 20,000 | 2 | 1.615 | 0.522 | 0.1006 | 2.773 |
| 200,000 | 1 | 1.547 | 0.506 | 0.0356 | 10.000 |
| 200,000 | 2 | 1.499 | 0.498 | 0.0089 | 10.977 |

All values in chips per hand (the solver's `exploitability_raw`, unit
`chips/game`).

### Findings

1. **The strategies converge.** Aggregated as the closed form states them,
   poker-eval's strategies approach the equilibrium, and their exact
   exploitability falls from about 0.29 to 0.01–0.04 chips per hand.
2. **The reported exploitability does not track convergence.** The figure
   the solver prints is 20 to 1,000 times the exact value and does not
   decrease with iterations (it is highest at 200,000). It cannot be used to
   decide when the solve has converged, and the solver's default stopping
   rule (`--target-mbb`, 1 mbb) relies on it: without `--target-mbb 0`, the
   same spot stopped after 256 iterations reporting 0 mbb, with strategies
   still far from equilibrium.
3. **Pot-sized bets.** With `"pot_sizing": true` and `"sizes": [1.0]` at a
   river root with `--pot 10`, the report shows the caller facing
   `to_call=1.00` (pot 11): a bet of 1 chip, not of the pot. The stored
   fixtures therefore use an absolute size (`"pot_sizing": false`,
   `"sizes": [10.0]`). This was observed once and is not stored as a fixture.

### Scope and caveats

* One game, one solver configuration (`external-mccfr`, `cpu_ref`, f64,
  `--br-samples 64`), one poker-eval build whose working tree had
  uncommitted solver changes (see the fixture headers). Findings 2 and 3
  are observations to be confirmed in poker-eval, not a verdict on it.
* The solver prints frequencies with one decimal; strategies read back
  carry up to 0.05 percentage point of rounding per action, which is
  negligible against the exploitabilities above.
* The exact checker covers one street, check/bet then fold/call. Larger
  trees need a larger exact checker (roadmap).
