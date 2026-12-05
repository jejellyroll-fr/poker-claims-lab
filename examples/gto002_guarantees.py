"""GTO-002: what an equilibrium guarantees, and the conditions behind it.

1. Two-player zero-sum (Kuhn): equilibrium = guaranteed floor; best
   response = more against one opponent, a lower floor; CFR iterates keep a
   floor degraded by their NashConv.
2. Multiplayer (three-player "odd one out"): an equilibrium payoff is not a
   guarantee once two opponents move together.
3. Abstraction (polarised river, one bet size in the solver, two in the
   game): the abstract guarantee overstates the real worst case.
4. Node locking: a best response to an estimated opponent is only as good as
   the estimate.
"""

from fractions import Fraction

from poker_claims_lab import guarantees as g
from poker_claims_lab import kuhn
from poker_claims_lab.cfr import KuhnCFR

print("1. Kuhn poker, P1, chips per hand (game value -1/18 = -0.0556)")
eq1, eq2 = kuhn.equilibrium(0.0)
always = kuhn.constant(kuhn.P2_INFOSETS, 1.0)
_, br = kuhn.best_response_p1(always)
print(f"{'P1 strategy':<34}{'vs always-aggressive':>22}{'worst case':>12}")
for name, s1 in (("equilibrium", eq1), ("best response to always-aggressive", br)):
    print(f"{name:<34}{kuhn.value(s1, always):>+22.4f}{g.security_p1(s1):>+12.4f}")

print(f"\n{'CFR iterations':<16}{'NashConv':>10}{'P1 worst case':>15}{'bound v - NashConv':>20}")
solver = KuhnCFR()
for n in (10, 100, 1000):
    solver.run(n - solver.iterations)
    a1, a2 = solver.average()
    print(f"{n:<16}{g.nash_conv(a1, a2):>10.4f}{g.security_p1(a1):>+15.4f}{g.security_lower_bound_p1(a1, a2):>+20.4f}")

print("\n2. Three-player odd one out")
print("pure equilibria:", ", ".join("".join(p) for p in g.pure_nash_equilibria()))
print("payoffs at LLL:", g.odd_one_out_payoffs(("L", "L", "L")))
print("payoffs at LRR (B and C both switch):", g.odd_one_out_payoffs(("L", "R", "R")))
value, p = g.security_vs_coalition(0)
print(f"A's guarantee against B and C together: {value} (picking L with probability {p})")
print("payoffs when all mix 1/2:", tuple(str(x) for x in g.mixed_payoffs([Fraction(1, 2)] * 3)))

print("\n3. Abstraction: caller's value in pots (nuts 1/4 of the bettor's hands)")
r = g.abstraction_report()
print(f"guarantee inside the abstract game (pot bet only):   {r.abstract_guarantee} = {float(r.abstract_guarantee):.4f}")
print(f"same strategy in the full game (2x pot read as pot): {r.mapped_worst_case} = {float(r.mapped_worst_case):.4f}")
print(f"value of the full game (MDF for each size):          {r.full_game_value} = {float(r.full_game_value):.4f}")
print(f"overstatement {r.overstatement}, loss against the full-game equilibrium {r.loss_vs_full_equilibrium}")

print("\n4. Node locking: bettor locked at 40 % bluffs, pot-sized bet")
action, rows = g.node_lock_sensitivity(0.40, (0.20, 0.30, 1 / 3, 0.40, 0.50))
print(f"locked response: always {action}")
print(f"{'true bluffs':>12}{'locked':>9}{'MDF mix':>9}{'best':>7}")
for row in rows:
    print(f"{row.true_bluff_share:>12.1%}{round(row.locked, 12) + 0.0:>+9.3f}{round(row.equilibrium, 12) + 0.0:>+9.3f}{row.best_response:>+7.3f}")
