"""CFR (Zinkevich et al., 2007) on Kuhn poker: exploitability of the average strategy.

The benchmark behind GTO-001/GTO-003/EXP-001: a solver output is an
approximation whose distance to equilibrium can be measured exactly here.
"""

import sys

from poker_claims_lab import kuhn
from poker_claims_lab.cfr import KuhnCFR, exploitability_curve

top = int(sys.argv[1]) if len(sys.argv) > 1 else 10_000
checkpoints = [c for c in (10, 100, 1_000, 10_000, 100_000) if c <= top]

print(f"{'iterations':>10}  {'exploitability (chips/hand)':>28}")
for n, expl in exploitability_curve(checkpoints):
    print(f"{n:>10}  {expl:>28.5f}")

s1, s2 = KuhnCFR().run(top).average()
print(f"\nP1 average strategy: {kuhn.describe(s1)}")
print(f"P2 average strategy: {kuhn.describe(s2)}")
print(f"value: {kuhn.value(s1, s2):+.5f} (exact {float(kuhn.GAME_VALUE):+.5f})")
