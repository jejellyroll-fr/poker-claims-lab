"""GTO-003 and EXP-001: what simplifying a mixed strategy costs.

GTO-003: round P2's equilibrium frequencies to a grid (pure = 0 % / 100 %,
then 25 %, 10 %, 5 % steps) and measure P2's exploitability.

EXP-001: P1 has a continuum of equilibria (alpha in [0, 1/3]). Moving from the
one a solver happened to return to another one is a deviation that costs
nothing; and the same rounding applied to P1 can also be free.
"""

from poker_claims_lab import kuhn


def rounded(strategy, step):
    return {k: min(1.0, max(0.0, round(p / step) * step)) for k, p in strategy.items()}


s1_eq, s2_eq = kuhn.equilibrium(alpha=1 / 6)

print("P2 equilibrium rounded to a grid:")
for step in (1.0, 0.25, 0.10, 0.05):
    loss = kuhn.p2_exploitability(rounded(s2_eq, step))
    print(f"  step {step:>4.0%}: P2 exploitability {loss:.5f} chips/hand")

print("\nP1 equilibria along alpha (each is a deviation from alpha = 0):")
for alpha in (0.0, 0.1, 0.2, 1 / 3):
    s1, _ = kuhn.equilibrium(alpha)
    print(f"  alpha={alpha:.3f}: P1 exploitability {kuhn.p1_exploitability(s1):.2e}")

print("\nP1 non-equilibrium deviation (bet Q half the time):")
s1, _ = kuhn.equilibrium(0.0)
s1 = dict(s1)
s1[(kuhn.Q, "")] = 0.5
print(f"  P1 exploitability {kuhn.p1_exploitability(s1):.5f} chips/hand")
