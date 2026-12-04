"""EV-002: a "protection" bet is only worth what it denies.

Turn, pot 10, bet 7. Hero has a strong but beatable hand. Hands are checked
down when hero checks (no river betting: a stated simplification).

Spot A: the hands that fold have almost no equity (2 %). Folding them gains
nothing, and only better hands call: the bet loses.
Spot B: the hands that fold are draws with 35 % equity. Denying that equity
is worth more than what the bet loses against the calling range.
"""

from poker_claims_lab.ev import Holding, ev_bet, ev_check

POT, BET = 10.0, 7.0

spots = {
    "A: folds have ~no equity": [
        Holding(0.4, equity_if_checked=0.15, equity_if_called=0.15, calls=True),
        Holding(0.6, equity_if_checked=0.98, equity_if_called=0.98, calls=False),
    ],
    "B: folds are live draws": [
        Holding(0.2, equity_if_checked=0.15, equity_if_called=0.15, calls=True),
        Holding(0.8, equity_if_checked=0.65, equity_if_called=0.65, calls=False),
    ],
}

for name, villain in spots.items():
    check, bet = ev_check(POT, villain), ev_bet(POT, BET, villain)
    best = "bet" if bet > check else "check"
    print(f"{name:<26} EV(check)={check:5.2f}  EV(bet)={bet:5.2f}  -> {best}")

a, b = spots.values()
assert ev_bet(POT, BET, a) < ev_check(POT, a)
assert ev_bet(POT, BET, b) > ev_check(POT, b)
