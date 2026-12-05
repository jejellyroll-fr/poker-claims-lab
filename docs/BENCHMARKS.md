# Solver benchmarks

> A solver output is not a universal truth.

poker-claims-lab does not take a solver's word for its own convergence. It
re-checks the strategies a solver returns **exactly**, on games small enough
to compute [best responses](GLOSSARY.md#best-response) without sampling.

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

The exact model is `poker_claims_lab.subgame.RiverGame`: exact [EV](GLOSSARY.md#expected-value), best
responses and [exploitability](GLOSSARY.md#exploitability) (half the [NashConv](GLOSSARY.md#nashconv), chips per hand), plus a
[CFR+](GLOSSARY.md#regret) solver. Its CFR+ reaches 1.500 bluff combos and 50.0 % calls with an
exact exploitability of 0.0004 chips/hand after 2,000 iterations.

## poker-eval `pe-preflop-solve` (sampled external MCCFR)

Outputs stored in [`data/pokereval/`](../data/pokereval), with the command,
date and poker-eval revision in each file's header. Recorded with
`scripts/record_pokereval_fixtures.py` from a clean poker-eval build, and
re-checked by `examples/solver_verification.py` and `tests/test_subgame.py`.
Each run is stored twice with the same seed, so with the same strategies:

* once with the solver's default exploitability measurement (sampled best
  response);
* once with `--br-mode exact` (files ending in `_exact`).

The revision recorded is poker-eval
[#580](https://github.com/jejellyroll-fr/poker-eval/pull/580), which adds
`--br-mode`. Its default (sampled) output is the same as master `d61617e6`,
checked run by run.

poker-eval reports the **NashConv**, the sum of both players' best-response
gains, in `exploitability_raw`. The exact checker here reports
exploitability, their average. The table compares them on the same scale.

| iterations | seed | bluff combos | call | exact NashConv (checker × 2) | reported, sampled BR | reported, `--br-mode exact` |
| --- | --- | --- | --- | --- | --- | --- |
| 2,000 | 1 | 1.249 | 0.593 | 0.589 | 6.641 | 0.589 |
| 2,000 | 2 | 1.130 | 0.551 | 0.582 | 4.844 | 0.583 |
| 20,000 | 1 | 1.537 | 0.497 | 0.068 | 7.617 | 0.071 |
| 20,000 | 2 | 1.615 | 0.522 | 0.201 | 4.961 | 0.203 |
| 200,000 | 1 | 1.547 | 0.506 | 0.071 | 4.570 | 0.072 |
| 200,000 | 2 | 1.499 | 0.498 | 0.018 | 3.594 | 0.016 |

All values in chips per hand (`exploitability_raw`, unit `chips/game`).

**How to read the columns:**

| column | meaning | at [equilibrium](GLOSSARY.md#nash-equilibrium) |
| --- | --- | --- |
| iterations | how long the solver ran | — |
| seed | the random seed of the run; two seeds show run-to-run noise | — |
| bluff combos | how many of the 6 missed hands the bettor bluffs with, in total | 1.5 |
| call | how often the caller calls a bet | 0.5 |
| exact NashConv | the truth: how far the strategies are from equilibrium, computed exactly here | 0 |
| reported, sampled BR | what poker-eval prints by default | should be close to the exact NashConv |
| reported, `--br-mode exact` | what poker-eval prints with its exact measurement | should equal the exact NashConv |

### The table in pictures

**1. What the solver reports versus the truth.** The default figure (red)
stays between 3.6 and 7.6 chips whatever the number of iterations, while
the true distance from equilibrium (green) falls towards 0:

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#cf222e, #1a7f37"}}}}%%
xychart-beta
    title "NashConv per run: reported by default (red) vs exact (green), chips per hand"
    x-axis "iterations · seed" ["2k · 1", "2k · 2", "20k · 1", "20k · 2", "200k · 1", "200k · 2"]
    y-axis "chips per hand" 0 --> 8
    line [6.641, 4.844, 7.617, 4.961, 4.570, 3.594]
    line [0.589, 0.582, 0.068, 0.201, 0.071, 0.018]
```

How many times too high the default figure is (reported sampled ÷ exact):

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#cf222e"}}}}%%
xychart-beta
    title "Default report divided by the exact value"
    x-axis "iterations · seed" ["2k · 1", "2k · 2", "20k · 1", "20k · 2", "200k · 1", "200k · 2"]
    y-axis "× too high" 0 --> 210
    bar [11.3, 8.3, 112.0, 24.7, 64.4, 199.7]
```

The better the strategies get, the worse the overstatement: the default
figure measures something that does not shrink (see finding 2).

**2. The exact measurement agrees, and shows the convergence.** Zoomed on
the exact values. The checker here (green) and poker-eval's
`--br-mode exact` (blue) are drawn on top of each other: the lines overlap
because they differ by at most 0.003 chips.

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#1a7f37, #0969da"}}}}%%
xychart-beta
    title "Exact NashConv: this checker (green) and --br-mode exact (blue)"
    x-axis "iterations · seed" ["2k · 1", "2k · 2", "20k · 1", "20k · 2", "200k · 1", "200k · 2"]
    y-axis "chips per hand" 0 --> 0.65
    line [0.589, 0.582, 0.068, 0.201, 0.071, 0.018]
    line [0.589, 0.583, 0.071, 0.203, 0.072, 0.016]
```

**3. The strategies approach the equilibrium.** Grey: the equilibrium value
(1.5 bluff combos, calling half the time).

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#bf8700, #8c959f"}}}}%%
xychart-beta
    title "Bluff combos per run (equilibrium: 1.5)"
    x-axis "iterations · seed" ["2k · 1", "2k · 2", "20k · 1", "20k · 2", "200k · 1", "200k · 2"]
    y-axis "bluff combos" 1 --> 1.7
    line [1.249, 1.130, 1.537, 1.615, 1.547, 1.499]
    line [1.5, 1.5, 1.5, 1.5, 1.5, 1.5]
```

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#0969da, #8c959f"}}}}%%
xychart-beta
    title "Call frequency per run (equilibrium: 0.5)"
    x-axis "iterations · seed" ["2k · 1", "2k · 2", "20k · 1", "20k · 2", "200k · 1", "200k · 2"]
    y-axis "call frequency" 0.45 --> 0.62
    line [0.593, 0.551, 0.497, 0.522, 0.506, 0.498]
    line [0.5, 0.5, 0.5, 0.5, 0.5, 0.5]
```

After 2,000 iterations both runs bluff too little and call too much; from
20,000 iterations on, they sit close to the equilibrium. Seed 2 at 20,000
iterations bluffs a little too much (1.615), which is why its exact
NashConv (0.201) is higher than seed 1's (0.068).

### Findings

1. **The strategies converge.** Aggregated as the closed form states them,
   poker-eval's strategies approach the equilibrium. Their exact NashConv
   falls from about 0.59 to 0.02–0.07 chips per hand.
2. **The default reported exploitability does not track convergence.** With
   the default sampled best response, the solver reports 8 to 200 times the
   exact value, and the figure does not decrease with iterations. The cause
   is that the sampled best response deals every hand first, then picks the
   best action per dealt history. It therefore sees the opponent's cards: a
   clairvoyant upper bound that no [sample](GLOSSARY.md#sample) count lowers. Reported as poker-eval
   issue [#579](https://github.com/jejellyroll-fr/poker-eval/issues/579).

   ```mermaid
   flowchart LR
       subgraph S["Sampled best response (default)"]
           D1["Deal both hands"] --> C1["Pick the best action<br/>knowing the opponent's cards"]
           C1 --> O1["❌ clairvoyant:<br/>stays high forever"]
       end
       subgraph E["Exact best response"]
           D2["Only your own hand<br/>is known"] --> C2["Pick the best action<br/>against the opponent's range"]
           C2 --> O2["✅ true NashConv:<br/>falls as the solver converges"]
       end
       classDef bad fill:#ffebe9,stroke:#cf222e,color:#0d1117
       classDef good fill:#dafbe1,stroke:#1a7f37,color:#0d1117
       class O1 bad
       class O2 good
   ```

   The default stopping rule (`--target-mbb`) relies on this figure, so the
   fixtures are recorded with `--target-mbb 0`.
3. **The exact measurement agrees.** With `--br-mode exact`
   ([#580](https://github.com/jejellyroll-fr/poker-eval/pull/580)), poker-eval
   enumerates the river deals and reports the exact NashConv. It agrees with
   the checker here within the 0.1 % rounding of the printed frequencies
   (at most 0.003 chips).

Two earlier observations did not hold. They came from a poker-eval build with
uncommitted local changes, and neither reproduces on a clean master:

* a pot-sized bet (`"pot_sizing": true`, `"sizes": [1.0]`) did come out as a
  bet of 1 chip on that build, but not on master;
* without `--target-mbb 0` the solve did stop after 256 iterations on that
  build, but not on master.

### Scope and caveats

* One game, one solver configuration (`external-mccfr`, `cpu_ref`, f64,
  `--br-samples 64`). The fixtures use an absolute bet size so that the bet
  the solver plays is exactly the game's (`to_call=10.00` in the report).
* The solver prints frequencies with one decimal; strategies read back
  carry up to 0.05 percentage point of rounding per action, which is
  negligible against the exploitabilities above.
* The exact checker covers one street, check/bet then fold/call. Larger
  trees need a larger exact checker (roadmap).
