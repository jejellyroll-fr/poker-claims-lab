"""GTO-002: what an approximate equilibrium guarantees, and what it does not.

Two computations, in the units of their games:

1. Kuhn poker. CFR's average strategy after 10, 100 and 1000 iterations is an
   *approximate* equilibrium. Each player's best-response gain (their
   unilateral regret) is reported separately, because each player's floor
   depends on the OTHER player's regret:

       security(s1) = min_{s2'} u(s1, s2') = v - eps2
       security(s2) = -v - eps1                (in P2's own chips)

   The NashConv gives the looser joint bound v - (eps1 + eps2).

2. A 2x2 zero-sum game. The profile ((1/2 + d, 1/2 - d), (1/2 + d, 1/2 - d))
   has NashConv 4d and each player's floor is -2d, yet for every d > 0
   NEITHER strategy is a best response to the other: the best response is
   pure, since the payoff is linear in a deviation while the profile value is
   quadratic. Small residual does not mean mutual best responses.

Run: python examples/gto002_approximate_equilibrium.py
"""

from poker_claims_lab import cfr, guarantees

ITERATIONS = (10, 100, 1000)


def kuhn_table() -> list[tuple[int, dict[str, float]]]:
    solver = cfr.KuhnCFR()
    rows = []
    for target in ITERATIONS:
        solver.run(target - solver.iterations)
        rows.append((target, guarantees.security_bounds(*solver.average())))
    return rows


def main() -> None:
    print("Kuhn poker: CFR average strategy, chips per hand from P1's point of view")
    print(f"{'iterations':>10} {'eps1':>8} {'eps2':>8} {'NashConv':>9} {'P1 floor':>9} {'v-NashConv':>11}")
    for target, b in kuhn_table():
        print(
            f"{target:>10} {b['eps1']:>8.4f} {b['eps2']:>8.4f} "
            f"{b['nash_conv']:>9.4f} {b['p1_floor']:>9.4f} {b['p1_bound_from_nash_conv']:>11.4f}"
        )
    print(
        "The floor v - eps2 is the sharp one; v - NashConv is valid but looser. "
        "Each player's floor depends on the opponent's regret.\n"
    )

    print("2x2 game [[1, -1], [-1, 1]] (value 0): profile (1/2 + d, 1/2 - d)")
    print(f"{'d':>6} {'value':>8} {'eps each':>9} {'NashConv':>9} {'floor':>7} {'P1 BR?':>7} {'P2 BR?':>7}")
    for d in (0.01, 0.1):
        r = guarantees.near_equilibrium(d)
        print(
            f"{d:>6} {r.profile_value:>8.4f} {r.eps1:>9.4f} {r.nash_conv:>9.4f} "
            f"{r.p1_floor:>7.4f} {str(r.p1_best_response):>7} {str(r.p2_best_response):>7}"
        )
    print(
        "As d -> 0 the residual goes to 0, but neither strategy becomes a best response "
        "until d is exactly 0: approximate equilibria are not mutual best responses."
    )


if __name__ == "__main__":
    main()
