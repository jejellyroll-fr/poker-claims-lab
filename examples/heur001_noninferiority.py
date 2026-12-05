"""HEUR-001: deciding whether a heuristic generalises, with a margin.

Synthetic, seeded data (poker_claims_lab.noninferiority.toy_scenarios):
per-decision EV losses (bb per decision) of a heuristic against a baseline,
on a development set and a hold-out set. The margin delta = 0.05
bb/decision and the ceiling 0.30 bb/decision are illustrative,
pre-registered numbers, not universal thresholds.

Each scenario is judged twice: by the old criterion ("hold-out loss not
significantly larger than development loss") and by the pre-registered
non-inferiority test with an absolute ceiling.
"""

from poker_claims_lab.noninferiority import (
    TOY_ALPHA,
    TOY_CEILING,
    TOY_MARGIN,
    TOY_SD,
    assess,
    n_per_set_for_power,
    naive_not_significantly_worse,
    power_non_inferiority,
    toy_scenarios,
)

print(f"margin {TOY_MARGIN} bb/decision, ceiling {TOY_CEILING} bb/decision, one-sided alpha {TOY_ALPHA}\n")
print(f"{'scenario':<34}{'n/set':>6}{'degradation [90% CI]':>28}{'hold-out':>10}  {'margin test':<15}"
      f"{'ceiling':<14}{'verdict':<25}old criterion")
for name, (dev, hold) in toy_scenarios().items():
    a = assess(dev, hold, TOY_MARGIN, TOY_CEILING, TOY_ALPHA)
    old = "generalises" if naive_not_significantly_worse(dev, hold, TOY_ALPHA) else "does not"
    ci = f"{a.degradation:+.3f} [{a.lower:+.3f}, {a.upper:+.3f}]"
    print(f"{name:<34}{hold.n:>6}{ci:>28}{hold.mean:>10.3f}  {a.degradation_outcome:<15}"
          f"{a.ceiling_outcome:<14}{a.verdict:<25}{old}")

print("\npower to show non-inferiority (true degradation 0, independent decisions):")
for n in (30, 100, 310, 1000):
    print(f"  {n:>5} decisions per set: {power_non_inferiority(TOY_SD, n, TOY_MARGIN):.0%}")
print(f"decisions per set for 80 % power: {n_per_set_for_power(TOY_SD, TOY_MARGIN)}")
