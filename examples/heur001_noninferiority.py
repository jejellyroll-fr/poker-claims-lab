"""HEUR-001: deciding whether a heuristic generalises, with a margin.

Synthetic, seeded data (poker_claims_lab.noninferiority.toy_scenarios):
per-decision EV losses (bb per decision) of a heuristic against a baseline,
on a development set and a hold-out set. The margin delta = 0.05
bb/decision and the ceiling 0.30 bb/decision are illustrative,
pre-registered numbers, not universal thresholds.

Each scenario is judged twice: by the old criterion ("hold-out loss not
significantly larger than development loss") and by the pre-registered
non-inferiority test with an absolute ceiling. Bounds use a Student-t
critical value with the number of clusters as degrees of freedom, so a
study with 40 boards is not judged as if it held 4000 independent
decisions.
"""

from poker_claims_lab.noninferiority import (
    MIN_CLUSTERS,
    TOY_ALPHA,
    TOY_CEILING,
    TOY_MARGIN,
    TOY_SD,
    assess,
    assess_paired,
    n_per_set_for_power,
    naive_not_significantly_worse,
    power_non_inferiority,
    toy_paired_scenario,
    toy_scenarios,
)

print(f"margin {TOY_MARGIN} bb/decision, ceiling {TOY_CEILING} bb/decision, one-sided alpha {TOY_ALPHA}\n")
print(f"{'scenario':<34}{'n/set':>6}{'clusters':>10}{'degradation [90% CI]':>28}{'hold-out':>10}  "
      f"{'margin test':<15}{'ceiling':<14}{'verdict':<25}old criterion")
for name, (dev, hold) in toy_scenarios().items():
    a = assess(dev, hold, TOY_MARGIN, TOY_CEILING, TOY_ALPHA)
    old = "generalises" if naive_not_significantly_worse(dev, hold, TOY_ALPHA) else "does not"
    ci = f"{a.degradation:+.3f} [{a.lower:+.3f}, {a.upper:+.3f}]"
    print(f"{name:<34}{hold.n:>6}{hold.clusters:>10}{ci:>28}{hold.mean:>10.3f}  {a.degradation_outcome:<15}"
          f"{a.ceiling_outcome:<14}{a.verdict:<25}{old}")

print("\nwhat the design changes (same game, three analyses):")
paired, holdout, development = toy_paired_scenario()
independent = assess(development, holdout, TOY_MARGIN, TOY_CEILING, TOY_ALPHA)
matched = assess_paired(paired, holdout, TOY_MARGIN, TOY_CEILING, TOY_ALPHA)
print(f"  40 boards x 25 matched decisions, 40 board clusters")
print(f"  unpaired (se = sqrt(se_dev^2 + se_hold^2)): se {independent.degradation_se:.4f}, "
      f"bound {independent.upper:+.4f}, {independent.verdict}")
print(f"  paired   (se of the per-pair differences) : se {matched.degradation_se:.4f}, "
      f"bound {matched.upper:+.4f}, {matched.verdict}")
print(f"  pairing removes the shared board shift; ignoring it overstates the uncertainty")
print(f"  degrees of freedom: {matched.df} (pairs/clusters), critical t {matched.critical:.3f} "
      f"instead of the normal {1.6449:.3f}")

print(f"\nminimum information: below {MIN_CLUSTERS} clusters a verdict is inconclusive, never supported")
from poker_claims_lab.noninferiority import Summary  # noqa: E402

six = Summary(0.100, 0.0005, 60, 6, "clustered")
six_hold = Summary(0.101, 0.0005, 60, 6, "clustered")
floor = assess(six, six_hold, TOY_MARGIN, TOY_CEILING, TOY_ALPHA)
print(f"  6 clusters, a bound of {floor.upper:+.4f} below the margin of {TOY_MARGIN}: "
      f"{floor.information} -> {floor.degradation_outcome}")
print(f"  raising the floor must be pre-registered: min_clusters=6 -> "
      f"{assess(six, six_hold, TOY_MARGIN, TOY_CEILING, TOY_ALPHA, min_clusters=6).degradation_outcome}")

print("\npower to show non-inferiority (true degradation 0, independent decisions):")
for n in (30, 100, 310, 1000):
    print(f"  {n:>5} decisions per set: {power_non_inferiority(TOY_SD, n, TOY_MARGIN):.0%}")
print(f"decisions per set for 80 % power: {n_per_set_for_power(TOY_SD, TOY_MARGIN)}")
print(f"  ... and with a design effect of 2 (clustered spots): "
      f"{n_per_set_for_power(TOY_SD, TOY_MARGIN, design_effect=2.0)}")
