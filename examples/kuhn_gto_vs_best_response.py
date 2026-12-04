"""GTO-001 and COMPLEX-001 on Kuhn poker.

An equilibrium strategy guarantees at least the game value, but it does not
maximise winnings against a fallible opponent: a best response does. And a
large edge does not need a complex game: Kuhn has 12 information sets.
"""

from poker_claims_lab import kuhn

eq1, eq2 = kuhn.equilibrium(alpha=0.0)
print(f"game value for P1: {float(kuhn.GAME_VALUE):+.4f} chips/hand")

opponents = {
    "always bets and calls": kuhn.constant(kuhn.P2_INFOSETS, 1.0),
    "never bluffs, calls only K": {
        (kuhn.J, "b"): 0.0, (kuhn.J, "c"): 0.0,
        (kuhn.Q, "b"): 0.0, (kuhn.Q, "c"): 0.0,
        (kuhn.K, "b"): 1.0, (kuhn.K, "c"): 1.0,
    },
    "equilibrium": eq2,
}

print(f"{'P2 plays':<28}{'P1 GTO':>10}{'P1 best response':>18}{'gap':>8}")
for name, s2 in opponents.items():
    gto = kuhn.value(eq1, s2)
    br, _ = kuhn.best_response_p1(s2)
    print(f"{name:<28}{gto:>+10.4f}{br:>+18.4f}{br - gto:>+8.4f}")
    assert br >= gto - 1e-12

# The best response against the "always" player is itself very exploitable.
_, br_strategy = kuhn.best_response_p1(opponents["always bets and calls"])
print(f"\nexploitability of that best response: {kuhn.p1_exploitability(br_strategy):.4f} chips/hand")
