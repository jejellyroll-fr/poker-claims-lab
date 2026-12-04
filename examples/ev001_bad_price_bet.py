"""EV-001: giving the opponent a bad price does not make a bet profitable.

River, pot 10. Hero holds a medium-strength hand. Villain's range is half
hands that beat hero, half air. Hero considers an overbet of 20.

Villain's price to call is poor (he needs 40 % equity), yet the bet loses
money compared with checking: air folds (hero would have won anyway) and
only better hands call.
"""

from poker_claims_lab.ev import Holding, ev_bet, ev_check, villain_call_price

POT, BET = 10.0, 20.0
villain = [
    Holding(weight=0.5, equity_if_checked=0.0, equity_if_called=0.0, calls=True),   # better hands
    Holding(weight=0.5, equity_if_checked=1.0, equity_if_called=1.0, calls=False),  # air
]

check = ev_check(POT, villain)
bet = ev_bet(POT, BET, villain)
print(f"villain needs {villain_call_price(POT, BET):.0%} equity to call")
print(f"EV(check) = {check:+.2f}")
print(f"EV(bet)   = {bet:+.2f}")
print(f"betting costs {check - bet:.2f} chips versus checking")
assert bet < check
