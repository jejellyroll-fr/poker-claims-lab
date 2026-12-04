"""Hold'em equity in pure Python: exact enumeration or seeded Monte Carlo.

This evaluator is deliberately simple (best 5 of 7 by brute force) so that it
can be read and audited. It is fast enough for flop/turn/river enumeration and
a few thousand Monte Carlo samples. For heavy work, use the optional
poker-eval backend (``poker_claims_lab.backends.pokereval_backend``) and
cross-check it against this one.

Cards are two-character strings: rank in ``23456789TJQKA``, suit in ``cdhs``.
"""

from __future__ import annotations

import itertools
import math
import random
from collections import Counter
from typing import Sequence

RANKS = "23456789TJQKA"
SUITS = "cdhs"
DECK = tuple(r + s for r in RANKS for s in SUITS)

HAND_CATEGORIES = (
    "high card", "pair", "two pair", "three of a kind", "straight",
    "flush", "full house", "four of a kind", "straight flush",
)


def parse(card: str) -> int:
    if len(card) != 2 or card[0].upper() not in RANKS or card[1].lower() not in SUITS:
        raise ValueError(f"invalid card {card!r}")
    return RANKS.index(card[0].upper()) * 4 + SUITS.index(card[1].lower())


def rank5(cards: Sequence[int]) -> tuple[int, ...]:
    """Comparable strength of exactly five cards: larger tuple wins."""
    ranks = sorted((c // 4 for c in cards), reverse=True)
    flush = len({c % 4 for c in cards}) == 1
    distinct = sorted(set(ranks), reverse=True)
    straight_high = None
    if len(distinct) == 5:
        if distinct[0] - distinct[4] == 4:
            straight_high = distinct[0]
        elif distinct == [12, 3, 2, 1, 0]:  # wheel: A-2-3-4-5
            straight_high = 3
    groups = sorted(Counter(ranks).items(), key=lambda rc: (rc[1], rc[0]), reverse=True)
    shape = [n for _, n in groups]
    order = [r for r, _ in groups]
    if straight_high is not None and flush:
        return (8, straight_high)
    if shape == [4, 1]:
        return (7, *order)
    if shape == [3, 2]:
        return (6, *order)
    if flush:
        return (5, *ranks)
    if straight_high is not None:
        return (4, straight_high)
    if shape == [3, 1, 1]:
        return (3, *order)
    if shape == [2, 2, 1]:
        return (2, *order)
    if shape == [2, 1, 1, 1]:
        return (1, *order)
    return (0, *ranks)


def best_hand(cards: Sequence[int]) -> tuple[int, ...]:
    if len(cards) < 5:
        raise ValueError("need at least five cards")
    return max(rank5(combo) for combo in itertools.combinations(cards, 5))


def category(cards: Sequence[str]) -> str:
    return HAND_CATEGORIES[best_hand([parse(c) for c in cards])[0]]


def equity(
    hands: Sequence[Sequence[str]],
    board: Sequence[str] = (),
    dead: Sequence[str] = (),
    samples: int | None = None,
    seed: int | None = None,
    max_enumeration: int = 250_000,
) -> list[float]:
    """Share of the pot each hand wins at showdown (ties split equally).

    Exact enumeration of the remaining board unless ``samples`` is given, in
    which case ``samples`` random runouts are drawn with ``random.Random(seed)``.
    Exact enumeration refuses to run past ``max_enumeration`` runouts.
    """
    if len(hands) < 2:
        raise ValueError("need at least two hands")
    pockets = [[parse(c) for c in h] for h in hands]
    if any(len(p) != 2 for p in pockets):
        raise ValueError("hold'em hands have exactly two cards")
    known = [parse(c) for c in board]
    if len(known) > 5:
        raise ValueError("board has at most five cards")
    used = [c for p in pockets for c in p] + known + [parse(c) for c in dead]
    if len(set(used)) != len(used):
        raise ValueError("a card appears twice")
    deck = [c for c in range(52) if c not in set(used)]
    need = 5 - len(known)

    if samples is None:
        count = math.comb(len(deck), need)
        if count > max_enumeration:
            raise ValueError(f"{count} runouts to enumerate; pass samples=N for Monte Carlo")
        runouts = itertools.combinations(deck, need)
        n = count
    else:
        if samples <= 0:
            raise ValueError("samples must be positive")
        rng = random.Random(seed)
        runouts = (rng.sample(deck, need) for _ in range(samples))
        n = samples

    shares = [0.0] * len(pockets)
    for runout in runouts:
        full_board = known + list(runout)
        scores = [best_hand(p + full_board) for p in pockets]
        top = max(scores)
        winners = [i for i, s in enumerate(scores) if s == top]
        for i in winners:
            shares[i] += 1 / len(winners)
    return [s / n for s in shares]


def monte_carlo_stderr(p: float, samples: int) -> float:
    """Binomial standard error of an equity estimated from ``samples`` runouts.

    Ties make the per-runout payoff non-binary, so this slightly overstates the
    error; it is a conservative bound.
    """
    return math.sqrt(max(p * (1 - p), 0.0) / samples)
