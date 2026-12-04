"""Zero-skill populations: what luck alone produces.

These simulations give the null hypothesis against which claims about
"winners" must be tested. If a pattern (concentration of profits in a few
players, a long-tailed distribution of results) appears just as strongly in a
population where *nobody* has an edge, the pattern is not evidence of skill.
Persistence across disjoint samples is evidence of skill (Potter van Loon et al., 2015).
"""

from __future__ import annotations

import math
import random
from statistics import correlation


def simulate_results(
    players: int,
    hands: int,
    sd_bb100: float,
    winrate_bb100: float | list[float] = 0.0,
    seed: int | None = None,
) -> list[float]:
    """Total result in big blinds of each player over ``hands`` hands.

    Uses the normal approximation of :mod:`poker_claims_lab.stats`. Every player
    has the same ``winrate_bb100`` unless a list (one per player) is given.
    """
    if players <= 0 or hands <= 0 or sd_bb100 <= 0:
        raise ValueError("players, hands and sd_bb100 must be positive")
    rates = winrate_bb100 if isinstance(winrate_bb100, list) else [winrate_bb100] * players
    if len(rates) != players:
        raise ValueError("one winrate per player")
    rng = random.Random(seed)
    sd = sd_bb100 * math.sqrt(hands / 100)
    return [rng.gauss(r * hands / 100, sd) for r in rates]


def top_share_of_profits(results: list[float], top_fraction: float = 0.2) -> float:
    """Share of all positive profits earned by the best ``top_fraction`` of players."""
    if not 0 < top_fraction <= 1:
        raise ValueError("top_fraction must be in (0, 1]")
    winnings = sorted((r for r in results if r > 0), reverse=True)
    total = sum(winnings)
    if total == 0:
        return 0.0
    k = max(1, round(top_fraction * len(results)))
    return sum(winnings[:k]) / total


def persistence(period_a: list[float], period_b: list[float]) -> float:
    """Pearson correlation of the same players' results over two disjoint periods."""
    if len(period_a) != len(period_b) or len(period_a) < 3:
        raise ValueError("need the same players (at least three) in both periods")
    return correlation(period_a, period_b)
