"""Expected value of simple betting decisions.

Conventions
-----------
* ``pot`` is the money already in the middle before the decision.
* EVs are measured as hero's share of the final pot minus what hero puts in
  *from now on*: money already in the pot is sunk.
* "Check" means the hand is checked down to showdown with no further betting.
  This is a modelling assumption, stated in every claim sheet that uses it.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


def required_equity(pot: float, call: float) -> float:
    """Equity a caller needs to break even: call / (final pot).

    ``pot`` already includes the bet being faced.
    """
    _check_positive(pot=pot, call=call)
    return call / (pot + call)


def ev_call(equity: float, pot: float, call: float) -> float:
    """EV of calling versus folding (folding is worth 0)."""
    _check_probability(equity=equity)
    _check_positive(pot=pot, call=call)
    return equity * (pot + call) - call


def break_even_fold_frequency(pot: float, bet: float) -> float:
    """Fold frequency a pure bluff (0 % equity when called) needs: bet / (pot + bet)."""
    _check_positive(pot=pot, bet=bet)
    return bet / (pot + bet)


@dataclass(frozen=True)
class Holding:
    """One part of the opponent's range, from hero's point of view.

    weight            relative frequency of this part of the range
    equity_if_checked hero's share of the pot if the hand is checked down
    equity_if_called  hero's share of the pot if hero bets and is called
    calls             whether this part of the range calls a bet
    """

    weight: float
    equity_if_checked: float
    equity_if_called: float
    calls: bool


def ev_check(pot: float, villain_range: Iterable[Holding]) -> float:
    """EV of checking down: hero's expected share of the current pot."""
    parts = _normalised(villain_range)
    return sum(w * h.equity_if_checked * pot for w, h in parts)


def ev_bet(pot: float, bet: float, villain_range: Iterable[Holding]) -> float:
    """EV of betting ``bet`` once, then showdown if called."""
    _check_positive(pot=pot, bet=bet)
    total = 0.0
    for w, h in _normalised(villain_range):
        if h.calls:
            total += w * (h.equity_if_called * (pot + 2 * bet) - bet)
        else:
            total += w * pot
    return total


def villain_call_price(pot: float, bet: float) -> float:
    """Equity the opponent needs to call hero's bet profitably."""
    return required_equity(pot + bet, bet)


# --- Value bet against a single calling hand (EV-003) -----------------------
#
# Terminal heads-up model: hero has equity ``e`` against villain's hand, the
# pot is ``pot``, hero may check (the hand is checked down) or bet ``bet``,
# and villain then folds or calls (no raise, no later betting, no rake).
# EVs are measured from the decision point. These functions accept
# ``fractions.Fraction`` as well as floats, so examples and tests can use
# exact arithmetic.


def ev_check_showdown(equity, pot):
    """Hero's EV of checking down: ``e * pot``."""
    _check_probability(equity=equity)
    _check_positive(pot=pot)
    return equity * pot


def ev_bet_called(equity, pot, bet):
    """Hero's EV of betting when villain calls: ``e * (pot + 2 bet) - bet``."""
    _check_probability(equity=equity)
    _check_positive(pot=pot, bet=bet)
    return equity * (pot + 2 * bet) - bet


def villain_call_gain(equity, pot, bet):
    """Villain's EV of calling minus folding: ``(1 - e) (pot + 2 bet) - bet``.

    ``equity`` is hero's; villain wins the rest. Folding is worth 0 to villain
    from the decision point.
    """
    _check_probability(equity=equity)
    _check_positive(pot=pot, bet=bet)
    return (1 - equity) * (pot + 2 * bet) - bet


def value_bet_gain(equity, pot, bet):
    """Hero's EV of bet-and-called minus check: ``(2 e - 1) bet``."""
    return ev_bet_called(equity, pot, bet) - ev_check_showdown(equity, pot)


def mutual_profit_interval(pot, bet):
    """Hero equities for which the bet beats checking AND the call beats folding.

    Returns the open interval ``(1/2, (pot + bet) / (pot + 2 bet))``. It is
    never empty when ``pot > 0``; at either end one of the two gains is 0.
    """
    _check_positive(pot=pot, bet=bet)
    half = (pot + bet) / (2 * (pot + bet))  # 1/2 in the inputs' own number type
    return (half, (pot + bet) / (pot + 2 * bet))


def _normalised(villain_range: Iterable[Holding]) -> list[tuple[float, Holding]]:
    parts = list(villain_range)
    if not parts:
        raise ValueError("villain_range is empty")
    for h in parts:
        if h.weight < 0:
            raise ValueError("weights must be non-negative")
        _check_probability(equity_if_checked=h.equity_if_checked, equity_if_called=h.equity_if_called)
    total = sum(h.weight for h in parts)
    if total <= 0:
        raise ValueError("weights must sum to a positive number")
    return [(h.weight / total, h) for h in parts]


def _check_positive(**values: float) -> None:
    for name, value in values.items():
        if value <= 0:
            raise ValueError(f"{name} must be positive, got {value}")


def _check_probability(**values: float) -> None:
    for name, value in values.items():
        if not 0.0 <= value <= 1.0:
            raise ValueError(f"{name} must be in [0, 1], got {value}")
