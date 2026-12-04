"""Kuhn poker: exact values, best responses and exploitability.

Kuhn poker (Kuhn, 1950) is the smallest poker game with bluffing: a
three-card deck (J < Q < K), one card each, an ante of 1, one bet size of 1.

    P1 checks or bets.
      after a bet:  P2 folds (P1 +1) or calls (showdown for 2)
      after check:  P2 checks (showdown for 1) or bets
          after check-bet: P1 folds (P1 -1) or calls (showdown for 2)

It is small enough to compute everything exactly, which makes it the
reference test bench for claims about equilibrium (GTO) play.

Strategies
----------
A behaviour strategy maps each information set ``(card, history)`` to the
probability of the *aggressive* action:

=========  ==========  ===========================
player     history     aggressive action
=========  ==========  ===========================
P1         ``""``      bet  (otherwise check)
P1         ``"cb"``    call (otherwise fold)
P2         ``"b"``     call (otherwise fold)
P2         ``"c"``     bet  (otherwise check)
=========  ==========  ===========================

All values are expected chips per hand for P1. The game value is -1/18.
"""

from __future__ import annotations

import itertools
from fractions import Fraction
from typing import Mapping

J, Q, K = 0, 1, 2
CARDS = (J, Q, K)
CARD_NAMES = {J: "J", Q: "Q", K: "K"}
DEALS = tuple((a, b) for a in CARDS for b in CARDS if a != b)

P1_INFOSETS = tuple((c, h) for c in CARDS for h in ("", "cb"))
P2_INFOSETS = tuple((c, h) for c in CARDS for h in ("b", "c"))

GAME_VALUE = Fraction(-1, 18)

Strategy = Mapping[tuple[int, str], float]


def deal_value(c1: int, c2: int, s1: Strategy, s2: Strategy) -> float:
    """Expected chips for P1 once the cards are dealt."""
    win = 1 if c1 > c2 else -1
    p_call = s2[(c2, "b")]
    v_bet = p_call * 2 * win + (1 - p_call) * 1
    p_call_back = s1[(c1, "cb")]
    v_check_bet = p_call_back * 2 * win + (1 - p_call_back) * -1
    p_bet = s2[(c2, "c")]
    v_check = p_bet * v_check_bet + (1 - p_bet) * win
    p_open = s1[(c1, "")]
    return p_open * v_bet + (1 - p_open) * v_check


def value(s1: Strategy, s2: Strategy) -> float:
    """Expected chips per hand for P1 (P2 gets the negative)."""
    _check(s1, P1_INFOSETS)
    _check(s2, P2_INFOSETS)
    return sum(deal_value(a, b, s1, s2) for a, b in DEALS) / len(DEALS)


def pure_strategies(infosets: tuple[tuple[int, str], ...]):
    for bits in itertools.product((0.0, 1.0), repeat=len(infosets)):
        yield dict(zip(infosets, bits))


def best_response_p1(s2: Strategy) -> tuple[float, dict]:
    """Best pure response for P1 to ``s2``: (value for P1, strategy)."""
    return max(((value(s1, s2), s1) for s1 in pure_strategies(P1_INFOSETS)), key=lambda t: t[0])


def best_response_p2(s1: Strategy) -> tuple[float, dict]:
    """Best pure response for P2 to ``s1``: (value for P2, strategy)."""
    return max(((-value(s1, s2), s2) for s2 in pure_strategies(P2_INFOSETS)), key=lambda t: t[0])


def exploitability(s1: Strategy, s2: Strategy) -> float:
    """Average gain of best responses against the profile, in chips per hand.

    ``(BR1(s2) + BR2(s1)) / 2``. It is zero exactly at a Nash equilibrium
    and positive everywhere else.
    """
    return (best_response_p1(s2)[0] + best_response_p2(s1)[0]) / 2


def p1_exploitability(s1: Strategy) -> float:
    """How much P1 loses against a best response, relative to the game value."""
    return best_response_p2(s1)[0] - float(-GAME_VALUE)


def p2_exploitability(s2: Strategy) -> float:
    """How much P2 loses against a best response, relative to the game value."""
    return best_response_p1(s2)[0] - float(GAME_VALUE)


def equilibrium(alpha: float = 0.0) -> tuple[dict, dict]:
    """One member of Kuhn's family of equilibria, ``0 <= alpha <= 1/3``.

    P1 bets J with probability alpha, never bets Q, bets K with 3*alpha, and
    calls a check-bet with Q with probability alpha + 1/3. P2's equilibrium
    strategy is unique.
    """
    if not 0.0 <= alpha <= 1 / 3 + 1e-12:
        raise ValueError("alpha must lie in [0, 1/3]")
    s1 = {
        (J, ""): alpha, (J, "cb"): 0.0,
        (Q, ""): 0.0, (Q, "cb"): alpha + 1 / 3,
        (K, ""): 3 * alpha, (K, "cb"): 1.0,
    }
    s2 = {
        (J, "b"): 0.0, (J, "c"): 1 / 3,
        (Q, "b"): 1 / 3, (Q, "c"): 0.0,
        (K, "b"): 1.0, (K, "c"): 1.0,
    }
    return s1, s2


def constant(infosets, p: float) -> dict:
    """Strategy taking the aggressive action with the same probability everywhere."""
    return {i: p for i in infosets}


def describe(strategy: Strategy) -> str:
    return ", ".join(
        f"{CARD_NAMES[c]}{'/' + h if h else '/open'}={p:.3f}" for (c, h), p in sorted(strategy.items())
    )


def _check(strategy: Strategy, infosets) -> None:
    missing = [i for i in infosets if i not in strategy]
    if missing:
        raise ValueError(f"strategy is missing information sets {missing}")
    for i in infosets:
        if not 0.0 <= strategy[i] <= 1.0:
            raise ValueError(f"probability at {i} must be in [0, 1]")
