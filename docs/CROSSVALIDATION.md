# Cross-validation of the exact benchmarks

> Two implementations agreeing on one small game is a check, not a validation.

Issue #26 asked for the game-theoretic benchmarks to be cross-validated
against independent implementations, with a pinned OpenSpiel comparison, and
for the results to be recorded so CI can check them without the optional
backend installed.

**Status.** Both halves have run. The independent oracle is green in CI, and
the OpenSpiel comparison was executed on 7 December 2026 with
`open_spiel==2.0.2`: every value agrees with the repository to `1e-9`, and the
repository's equilibrium has a NashConv of 0 inside OpenSpiel's own Kuhn tree.
The fixture records those numbers, so the main CI checks them without the
optional backend installed, and `.github/workflows/openspiel.yml` reinstalls
the pinned backend weekly, on demand, and whenever the harness, its tests or
the fixture change on `main`, to compare the fixture with a live tree.

## What is compared

| layer | implementation | where | runs in CI |
| :-- | :-- | :-- | :-- |
| repository | `kuhn.py`, `river.py`, `guarantees.py` | the package under test | yes |
| independent oracle | Kuhn walked history by history from the rules; river solved by a max-min grid search; best responses by enumerating pure strategies | [`scripts/openspiel_crossvalidation.py`](../scripts/openspiel_crossvalidation.py) | yes |
| OpenSpiel | `pyspiel.load_game("kuhn_poker")`, tabulated and best-responded inside OpenSpiel's own tree | same script, with the backend installed | weekly, on demand, and on pushes to `main` touching its files, [`.github/workflows/openspiel.yml`](../.github/workflows/openspiel.yml) |
| recorded fixture | exact values, tolerances and conventions | [`tests/fixtures/crossvalidation.json`](../tests/fixtures/crossvalidation.json) | yes |

The oracle shares no code with the package: it does not import `kuhn`,
`river`, `guarantees` or `games`, and it re-derives terminal payoffs from the
rules of the game (`cc`/`bc`/`bf`/`cbc`/`cbf`) instead of reusing a closed
form.

## Utility conventions

Every comparison converts to one convention first; a mismatch here looks
exactly like a maths error.

| quantity | this repository | OpenSpiel | conversion |
| :-- | :-- | :-- | :-- |
| utility | chips per hand for P1 | per-player vector at each terminal | take `returns[0]` |
| stakes | ante 1 each, bet 1, called bet worth 2 | same | none after the returns vector |
| game value (Kuhn, P1) | −1/18 ≈ −0.055556 | −1/18 | none |
| `nash_conv` | `BR_1 + BR_2` | sum of per-player best-response gains | none |
| `exploitability` | `nash_conv / 2` | `nash_conv / 2` | none |
| poker-eval `exploitability_raw` | a **NashConv**, twice as large | — | halve it before comparing |
| best response | one action per information set | same, when legal | a *clairvoyant* response is an upper bound only |

## Results (independent oracle versus repository)

Recorded in the fixture; `tests/test_crossvalidation.py` recomputes them.

| profile | value for P1 | `nash_conv` | largest difference |
| :-- | --: | --: | --: |
| uniform (0.5 everywhere) | +0.125000 | 0.916667 | 0.0 |
| always aggressive (1.0) | 0.000000 | 0.666667 | 0.0 |
| equilibrium, α = 0 | −0.055556 | 0.000000 | 0.0 |
| equilibrium, α = 1/3 | −0.055556 | 0.000000 | 0.0 |

Exact agreement at 1e-9, not merely closeness: both sides are exact
arithmetic over the same finite game.

| river check | independent oracle | repository | closed form |
| :-- | --: | --: | --: |
| caller's security, one bet size | 0.625000 | 0.625000 | 5/8 |
| caller's security, two bet sizes | 0.583333 | 0.583333 | 7/12 |

### Legal versus clairvoyant best response

Against the equilibrium P2, P1's **legal** best response earns the game
value, −1/18 ≈ −0.055556: the equilibrium is unexploitable. A response
allowed to look at P2's card earns +1/3, a gap of 7/18 ≈ 0.388889. That
number is the size of the error a "best response" makes when it is measured
by sampling per deal instead of per information set — the failure mode of
poker-eval's default measurement (docs/BENCHMARKS.md), and the reason this
repository's checker enumerates information sets.

The gap is zero against a card-blind opponent (the uniform profile), where a
legal response already extracts everything; it is recorded as zero so that
the distinction is not mistaken for a universal gap.

## Recorded solver runs

Six poker-eval runs (2 000, 20 000 and 200 000 iterations, two seeds each) are
read from `data/pokereval/*_exact.txt` and recorded in the fixture, so the
record is derived from the stored files rather than typed. Reported NashConv:

| iterations | seed 1 | seed 2 |
| --: | --: | --: |
| 2 000 | 0.589386 | 0.583047 |
| 20 000 | 0.070700 | 0.203040 |
| 200 000 | 0.071629 | 0.015917 |

The spread across seeds at the same iteration count (0.0159 to 0.5894 over
all six) is run-to-run noise from a sampled solver. Two seeds show that the
noise exists; they do not estimate it, and they do not make the benchmark a
validation.

## Reproducing

```bash
python scripts/openspiel_crossvalidation.py --report --no-openspiel   # oracle only, CI
python scripts/openspiel_crossvalidation.py --record                  # rewrite the fixture
pip install "open_spiel==2.0.2"                                        # optional backend
python scripts/openspiel_crossvalidation.py --report                  # all three layers
```

The pinned version is `OPENSPIEL_REQUIRED_VERSION = "2.0.2"`, the latest
PyPI release when the harness was written (August 2026). The harness refuses
to guess: it raises with a diagnostic listing the information states it found
if OpenSpiel's Kuhn tree or API differs from what it expects, rather than
comparing the wrong quantities.

## Limitations

* **Two games.** Kuhn poker and one-street polarised rivers are the smallest
  tractable games. Agreement here does not validate a solver on Leduc,
  full-ring NLHE or PLO trees, and this repository makes no such claim.
* **A different tree.** OpenSpiel's `kuhn_poker` is a different
  implementation from `kuhn.py`; agreement means the two trees agree on the
  values reported, not that either matches a solver's internal tree.
* **No approximate-solver cross-check inside OpenSpiel.** The approximate
  strategies checked exactly here are this repository's CFR+ output on the
  river subgame (`tests/test_subgame.py`, `docs/BENCHMARKS.md`), not an
  OpenSpiel CFR run.
* **Seeds.** Six recorded runs at two seeds each. That is enough to show
  dispersion exists, not to estimate it.
* **The live backend is checked out of band.** The comparison is recorded in
  the fixture, and the main CI only re-reads it, which installs nothing
  optional. The separate `.github/workflows/openspiel.yml` lane installs
  `open_spiel==2.0.2` weekly, on demand, and on pushes to `main` that touch
  the lane, the harness, its tests or the fixture, runs the comparison and
  asserts that the live numbers still match the recording at `1e-9`, so a
  stale fixture is caught — on `main`, after the merge, not on the pull
  request itself.
  A future release that changes the Kuhn tree makes the harness raise with the
  states it found, rather than compare different quantities.

## What the tests guarantee

`tests/test_crossvalidation.py` re-derives the fixture with the independent
oracle, checks the repository against both, verifies that the recorded solver
runs still match the stored files, and skips (with a reason) the OpenSpiel
comparison when `pyspiel` is absent; the optional lane runs that same
comparison against the real backend, and it fails if the live rows differ
from the fixture. It cannot detect a shared conceptual
error — for example, if both the oracle and the repository used the wrong bet
size — which is what independent human review (docs/REVIEW_LEDGER.md) is for.
