"""One-street river toy game: polarised bettor against a bluff-catcher.

The bettor holds either the nuts or air; the caller holds a hand that beats
air and loses to the nuts. The bettor bets ``bet`` into ``pot``. This is the
textbook model behind "minimum defence frequency" and "bluff ratio" advice,
and the simplest place to measure how a solver's answer depends on the
ranges it was given.
"""

from __future__ import annotations

from typing import Literal


def equilibrium_bluff_fraction(pot: float, bet: float) -> float:
    """Fraction of bluffs in the betting range that makes a bluff-catcher indifferent."""
    _check(pot, bet)
    return bet / (pot + 2 * bet)


def minimum_defence_frequency(pot: float, bet: float) -> float:
    """Calling frequency that makes a pure bluff break even: pot / (pot + bet)."""
    _check(pot, bet)
    return pot / (pot + bet)


def caller_ev(pot: float, bet: float, bluff_fraction: float) -> float:
    """EV of calling (vs folding, worth 0) given the bettor's actual bluff fraction."""
    _check(pot, bet)
    if not 0.0 <= bluff_fraction <= 1.0:
        raise ValueError("bluff_fraction must be in [0, 1]")
    return bluff_fraction * (pot + bet) - (1 - bluff_fraction) * bet


def best_response(pot: float, bet: float, bluff_fraction: float, tol: float = 1e-12) -> Literal["call", "fold", "indifferent"]:
    ev = caller_ev(pot, bet, bluff_fraction)
    if ev > tol:
        return "call"
    if ev < -tol:
        return "fold"
    return "indifferent"


def bluff_ev(pot: float, bet: float, call_frequency: float) -> float:
    """EV of a pure bluff given the caller's actual calling frequency."""
    _check(pot, bet)
    if not 0.0 <= call_frequency <= 1.0:
        raise ValueError("call_frequency must be in [0, 1]")
    return (1 - call_frequency) * pot - call_frequency * bet


def _check(pot: float, bet: float) -> None:
    if pot <= 0 or bet <= 0:
        raise ValueError("pot and bet must be positive")
