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


def show_interval(label, res, truth=None):
    """Print an interval, or say why there is none: never a number without its counts."""
    counts = f"{res.valid_resamples}/{res.resamples} resamples defined"
    if not res.defined:
        estimate = "undefined" if res.estimate is None else f"{res.estimate:.0%}"
        print(f"   {label:<17} {estimate} — interval undefined ({counts}); {res.reason}")
        return
    line = f"   {label:<17} {res.estimate:.0%} [{res.low:.0%}, {res.high:.0%}] ({counts})"
    if truth is not None:
        line += f"; true {truth:.0%} inside: {res.low <= truth <= res.high}"
    print(line)


print("Contributions of 10 strata in bb/100 (synthetic)\n")
show("A equal", [1.0] * 10)
show("B concentrated", [40, 40] + [2.5] * 8)
show("C signed", [5, 3, 2, 0, 0, 0, 0, 0, -1, -4])
show("D zero net total", [3, 2, 0, 0, 0, 0, 0, 0, -2, -3])

BAND = (0.70, 0.90)  # what "about 80 %" means, fixed in advance (illustrative)
MEANS = [0.4, 0.3] + [0.05] * 8  # true contribution per decision; true top-20 % share = 0.7 / 1.1
true_share = 0.7 / 1.1
print(f"\nE. 1,000 synthetic sessions x 20 decisions, 10 strata; true top-20 % share {true_share:.0%}")
records = toy_records(MEANS, clusters=1000, seed=1)
res = cluster_bootstrap_top_share(records, resamples=500, seed=1)
show_interval("top-20 % share", res, true_share)
print(f"   against the band {BAND[0]:.0%}-{BAND[1]:.0%}: {band_verdict(res, BAND)}"
      f" ({res.conditioning})")

# A resample with no positive contribution is undefined, not zero. A sparse sample
# must say so instead of announcing a share of nothing:
for name, small in (("all negative", [(1, "A", -1.0), (2, "B", -2.0)]),
                    ("one stratum", [(1, "A", 1.0), (2, "A", -2.0)]),
                    ("positive in 1 of 3 sessions", [(1, "A", 10.0), (2, "A", -1.0), (3, "B", -1.0)])):
    show_interval(name, cluster_bootstrap_top_share(small, resamples=200, seed=1))

# Coarser taxonomy: S1+S6, S2+S7, S3+S8, S4+S9, S5+S10.
pairs = [(c, f"P{(int(s[1:]) - 1) % 5 + 1}", v) for c, s, v in records]
res5 = cluster_bootstrap_top_share(pairs, resamples=500, seed=1)
show_interval("5 coarser strata", res5, 0.45 / 1.1)

dev = [r for r in records if r[0] % 2 == 0]
hold = [r for r in records if r[0] % 2 == 1]
show_interval("development half", cluster_bootstrap_top_share(dev, resamples=500, seed=1), true_share)
show_interval("hold-out half", cluster_bootstrap_top_share(hold, resamples=500, seed=1), true_share)

# Does the 90 % interval really contain the truth about 90 % of the time?
hits = undefined = 0
for seed in range(40):
    seed_res = cluster_bootstrap_top_share(toy_records(MEANS, clusters=1000, seed=seed), resamples=200, seed=seed)
    if not seed_res.defined:
        undefined += 1
        continue
    hits += seed_res.low <= true_share <= seed_res.high
print(f"   coverage of the 90 % interval over 40 seeds: {hits / 40:.0%}"
      f" ({undefined} interval(s) undefined)")
assert undefined == 0
assert hits == 38  # quoted in claims/STAT-004.md
