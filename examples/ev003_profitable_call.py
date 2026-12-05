"""EV-003: a profitable call by the opponent does not make a value bet useless.

Heads-up, terminal decision: pot 100, hero can check (the hand is checked
down) or bet a third of the pot. Hero has 70 % equity against villain's hand.
Villain always calls. No rake, no raise, no later betting.

Both players gain compared with their own alternative:
* villain's call beats folding, so villain "has enough equity to call";
* hero's bet beats checking, so the bet is not pointless.
Exact arithmetic (fractions) reproduces the numbers in claims/EV-003.md.
See also EV-001 (a bad price for villain does not make a bet good) and
EV-002 (protection bets).
"""

from fractions import Fraction as F

from poker_claims_lab.ev import (
    ev_bet_called,
    ev_check_showdown,
    mutual_profit_interval,
    value_bet_gain,
    villain_call_gain,
    villain_call_price,
)

POT = F(100)
BET = POT / 3
E = F(7, 10)  # hero's equity against villain's hand


def show(name, value):
    print(f"{name:<38} {str(value):>7} = {float(value):7.2f}")


print("pot 100, bet 100/3, hero equity 0.7, villain always calls\n")
show("villain: EV(call) - EV(fold)", villain_call_gain(E, POT, BET))
show("villain needs equity (pot odds)", villain_call_price(POT, BET))
show("hero: EV(check)", ev_check_showdown(E, POT))
show("hero: EV(bet | called)", ev_bet_called(E, POT, BET))
show("hero: EV(bet) - EV(check) = (2e-1) B", value_bet_gain(E, POT, BET))

low, high = mutual_profit_interval(POT, BET)
print(f"\nboth gains are positive for {low} < e < {high} (here {float(low):.2f} < e < {float(high):.2f})")

print("\nfrom the decision point, hero + villain always share the pot of 100:")
print(f"  hero checks          hero {float(E * POT):6.2f}   villain {float((1 - E) * POT):6.2f}")
print(f"  hero bets, fold      hero {float(POT):6.2f}   villain {0:6.2f}")
called = ev_bet_called(E, POT, BET)
print(f"  hero bets, call      hero {float(called):6.2f}   villain {float(POT - called):6.2f}")
print("villain's call beats folding (16.67 > 0) but villain is worse off than after a check (16.67 < 30).")

print("\nhero's gain and villain's call gain by hero equity (pot 100, bet 100/3):")
for tenth in range(3, 11):
    e = F(tenth, 10)
    print(f"  e = {float(e):.1f}   hero bet - check {float(value_bet_gain(e, POT, BET)):+7.2f}"
          f"   villain call - fold {float(villain_call_gain(e, POT, BET)):+7.2f}")

assert villain_call_gain(E, POT, BET) > 0 and value_bet_gain(E, POT, BET) > 0
