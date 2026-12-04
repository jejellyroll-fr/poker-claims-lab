"""Independent Chip Model (Malmuth-Harville).

Each remaining player finishes first with probability proportional to their
stack; once a player is placed, the next place is drawn the same way among
the others (Harville, 1973). ICM is a *model*: it ignores skill, position,
blind levels and future play.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Sequence


def icm_equity(stacks: Sequence[float], payouts: Sequence[float]) -> list[float]:
    """Expected prize money of each player."""
    if len(stacks) < 1:
        raise ValueError("need at least one player")
    if any(s <= 0 for s in stacks):
        raise ValueError("stacks must be positive (remove busted players)")
    if any(p < 0 for p in payouts):
        raise ValueError("payouts must be non-negative")
    n = len(stacks)
    prizes = list(payouts[:n]) + [0.0] * max(0, n - len(payouts))
    stacks = tuple(float(s) for s in stacks)

    @lru_cache(maxsize=None)
    def rec(remaining: frozenset) -> tuple[float, ...]:
        """Expected winnings of each player given ``remaining`` still compete."""
        out = [0.0] * n
        place = n - len(remaining)
        if not remaining or prizes[place:] == [0.0] * (n - place):
            return tuple(out)
        total = sum(stacks[i] for i in remaining)
        for i in remaining:
            p = stacks[i] / total
            out[i] += p * prizes[place]
            sub = rec(remaining - {i})
            for j in remaining:
                if j != i:
                    out[j] += p * sub[j]
        return tuple(out)

    return list(rec(frozenset(range(n))))


def chip_share(stacks: Sequence[float]) -> list[float]:
    total = sum(stacks)
    return [s / total for s in stacks]


def risk_premium(stacks: Sequence[float], payouts: Sequence[float], hero: int, villain: int) -> dict:
    """Equity needed to call an all-in under chip EV and under ICM.

    Hero and villain get it in for the smaller stack; the result compares the
    break-even equity in chips (always 50 % for an even-money confrontation)
    with the break-even equity in prize money.
    """
    if hero == villain:
        raise ValueError("hero and villain must differ")
    at_risk = min(stacks[hero], stacks[villain])
    base = icm_equity(stacks, payouts)[hero]

    def after(delta: float) -> float:
        new = list(stacks)
        new[hero] += delta
        new[villain] -= delta
        alive = [i for i, s in enumerate(new) if s > 0]
        eq = icm_equity([new[i] for i in alive], payouts) if hero in alive else None
        return eq[alive.index(hero)] if eq is not None else _busted_prize(stacks, payouts, hero, villain)

    win, lose = after(at_risk), after(-at_risk)
    needed = (base - lose) / (win - lose)
    return {"chip_ev_break_even": 0.5, "icm_break_even": needed, "equity_now": base, "if_win": win, "if_lose": lose}


def _busted_prize(stacks: Sequence[float], payouts: Sequence[float], hero: int, villain: int) -> float:
    """Prize for busting now: last paid place among the players left at that moment."""
    place = len(stacks) - 1  # hero finishes last among current players
    return payouts[place] if place < len(payouts) else 0.0
