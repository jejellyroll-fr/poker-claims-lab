"""GTO-002: a solver answer is only as good as the ranges it was given.

Polarised river bet of one pot. At equilibrium the bettor bluffs 1/3 of the
time and the bluff-catcher is indifferent between calling and folding. Against
real opponents who bluff more or less than that, the best response is a pure
call or a pure fold, and the "mixed" solver line leaves money on the table.
"""

from poker_claims_lab import river

POT, BET = 1.0, 1.0
eq = river.equilibrium_bluff_fraction(POT, BET)
mdf = river.minimum_defence_frequency(POT, BET)
print(f"equilibrium bluff fraction {eq:.1%}, minimum defence frequency {mdf:.0%}")

print(f"\n{'actual bluffs':>14}{'EV(call)':>10}{'best response':>15}{'EV lost by calling at MDF':>28}")
for bluffs in (0.10, 0.20, eq, 0.45, 0.60):
    ev_call = round(river.caller_ev(POT, BET, bluffs), 12) + 0.0  # avoid printing -0.000
    best = river.best_response(POT, BET, bluffs)
    best_ev = max(ev_call, 0.0)
    mdf_ev = mdf * ev_call
    print(f"{bluffs:>14.1%}{ev_call:>+10.3f}{best:>15}{best_ev - mdf_ev:>28.3f}")
