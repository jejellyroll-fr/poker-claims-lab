"""STAT-002 and STAT-003: how many hands, and does variance disappear?

Illustrative standard deviation: 100 bb/100 (a common order of magnitude for
6-max NLHE; plug in your own from your database).
"""

from poker_claims_lab import stats

SD = 100.0

print("Hands needed for a 95 % interval of +/- m bb/100 (STAT-002):")
for margin in (10, 5, 2, 1):
    print(f"  +/-{margin:>2} bb/100: {stats.hands_for_margin(SD, margin):>12,} hands")

lo, hi = stats.winrate_interval(5.0, SD, 50_000)
print(f"\nObserved 5 bb/100 over 50,000 hands -> 95 % interval [{lo:+.1f}, {hi:+.1f}] bb/100")

print("\nVariance in the long run (STAT-003), true winrate 2 bb/100:")
print(f"{'hands':>12}{'sd of total (bb)':>18}{'P(>=10 buy-ins below EV)':>27}{'P(losing)':>12}")
for n in (10_000, 100_000, 1_000_000, 10_000_000):
    print(
        f"{n:>12,}{stats.sd_of_total(SD, n):>18,.0f}"
        f"{stats.prob_behind_expectation(SD, n, 1_000):>27.1%}"
        f"{stats.prob_losing(2.0, SD, n):>12.2%}"
    )
