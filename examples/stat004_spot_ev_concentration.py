"""STAT-004: is expected value concentrated in about 20 % of spots?

Synthetic checks run BEFORE any real data (claims/STAT-004.md):
A. equal contributions, B. concentrated contributions, C. signed
contributions, D. a zero net total. Then E: synthetic decision records
grouped in sessions, with a cluster bootstrap interval, a pre-registered
"about 80 %" band, sensitivity to grouping and a disjoint split.
Nothing here measures real players.
"""

from poker_claims_lab.spots import band_verdict, cluster_bootstrap_top_share, signed_report, toy_records


def show(name, values):
    r = signed_report(values)
    fmt = lambda x: "undefined" if x is None else f"{x:.0%}"  # noqa: E731
    print(f"{name:<22} net {r['net']:+6.1f}  positive {r['positive_total']:5.1f} (top 20 %: {fmt(r['top_share_positive'])})"
          f"  negative {r['negative_total']:4.1f} (top 20 %: {fmt(r['top_share_negative'])})"
          f"  naive signed share: {fmt(r['naive_signed_top_share'])}")


print("Contributions of 10 strata in bb/100 (synthetic)\n")
show("A equal", [1.0] * 10)
show("B concentrated", [40, 40] + [2.5] * 8)
show("C signed", [5, 3, 2, 0, 0, 0, 0, 0, -1, -4])
show("D zero net total", [3, 2, 0, 0, 0, 0, 0, 0, -2, -3])

BAND = (0.70, 0.90)  # what "about 80 %" means, fixed in advance (illustrative)
MEANS = [0.4, 0.3] + [0.05] * 8  # true contribution per decision; true top-20 % share = 0.7 / 1.1
print(f"\nE. 1,000 synthetic sessions x 20 decisions, 10 strata; true top-20 % share {0.7 / 1.1:.0%}")
records = toy_records(MEANS, clusters=1000, seed=1)
est, lo, hi = cluster_bootstrap_top_share(records, resamples=500, seed=1)
print(f"   top-20 % share {est:.0%}, 90 % cluster-bootstrap interval [{lo:.0%}, {hi:.0%}]"
      f" -> against the band {BAND[0]:.0%}-{BAND[1]:.0%}: {band_verdict(lo, hi, BAND)}")

# Coarser taxonomy: S1+S6, S2+S7, S3+S8, S4+S9, S5+S10.
pairs = [(c, f"P{(int(s[1:]) - 1) % 5 + 1}", v) for c, s, v in records]
est5, lo5, hi5 = cluster_bootstrap_top_share(pairs, resamples=500, seed=1)
print(f"   same decisions in 5 coarser strata (true {0.45 / 1.1:.0%}): {est5:.0%} [{lo5:.0%}, {hi5:.0%}]")

dev = [r for r in records if r[0] % 2 == 0]
hold = [r for r in records if r[0] % 2 == 1]
for name, part in (("development half", dev), ("hold-out half", hold)):
    e, a, b = cluster_bootstrap_top_share(part, resamples=500, seed=1)
    print(f"   {name:<17} {e:.0%} [{a:.0%}, {b:.0%}]")

# Does the 90 % interval really contain the truth about 90 % of the time?
true_share = 0.7 / 1.1
hits = 0
for seed in range(40):
    _, a, b = cluster_bootstrap_top_share(toy_records(MEANS, clusters=1000, seed=seed), resamples=200, seed=seed)
    hits += a <= true_share <= b
print(f"   coverage of the 90 % interval over 40 seeds: {hits / 40:.0%}")
assert hits == 38  # quoted in claims/STAT-004.md
