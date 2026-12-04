"""EQ-001: raw equity, computed exactly or with a seeded Monte Carlo.

Raw equity is the share of the pot a hand wins if all cards are dealt with no
further betting. Whether a hand is worth *playing* also depends on how much of
that equity it realises once betting happens, which this tool does not model
yet (see the claim sheet).
"""

from poker_claims_lab.backends import pokereval_backend
from poker_claims_lab.equity import equity, monte_carlo_stderr

spots = [
    ("flop", [["Qs", "Jh"], ["8c", "8d"]], ["Ts", "9d", "2c"]),
    ("turn", [["As", "Kd"], ["7h", "7c"], ["Qs", "Qd"]], ["Js", "5d", "2c", "9h"]),
]
for street, hands, board in spots:
    eq = equity(hands, board)
    print(f"{street}: {' vs '.join(''.join(h) for h in hands)} on {' '.join(board)}: "
          + ", ".join(f"{e:.1%}" for e in eq))
    if pokereval_backend.available():
        print(f"      poker-eval cross-check: " + ", ".join(f"{e:.1%}" for e in pokereval_backend.equity(hands, board)))

N = 4_000
pre = equity([["Kc", "2d"], ["7s", "6s"]], samples=N, seed=7)
print(f"\npreflop K2o vs 76s ({N} samples): {pre[0]:.1%} +/- {1.96 * monte_carlo_stderr(pre[0], N):.1%}")
