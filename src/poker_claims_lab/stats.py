"""Winrates, confidence intervals and long-run variance.

Results over ``n`` hands are modelled as a sum of independent hands with mean
``winrate`` and standard deviation ``sd`` (both in big blinds per 100 hands).
By the central limit theorem the total over ``n`` hands is approximately
normal with mean ``winrate * n/100`` and standard deviation
``sd * sqrt(n/100)``. Independence and a fixed true winrate are modelling
assumptions: real winrates drift with games, opponents and the player.
"""

from __future__ import annotations

import math


def normal_cdf(x: float) -> float:
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def z_for_confidence(confidence: float) -> float:
    """Two-sided z score, by bisection on the normal CDF (no SciPy needed)."""
    if not 0 < confidence < 1:
        raise ValueError("confidence must be in (0, 1)")
    target = 0.5 + confidence / 2
    lo, hi = 0.0, 40.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if normal_cdf(mid) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def standard_error(sd_bb100: float, hands: int) -> float:
    """Standard error of the observed winrate, in bb/100."""
    _check(sd_bb100=sd_bb100, hands=hands)
    return sd_bb100 / math.sqrt(hands / 100)


def winrate_interval(observed_bb100: float, sd_bb100: float, hands: int, confidence: float = 0.95) -> tuple[float, float]:
    half = z_for_confidence(confidence) * standard_error(sd_bb100, hands)
    return observed_bb100 - half, observed_bb100 + half


def hands_for_margin(sd_bb100: float, margin_bb100: float, confidence: float = 0.95) -> int:
    """Hands needed for the confidence interval half-width to reach ``margin_bb100``."""
    _check(sd_bb100=sd_bb100, margin_bb100=margin_bb100)
    z = z_for_confidence(confidence)
    return math.ceil(100 * (z * sd_bb100 / margin_bb100) ** 2)


def sd_of_total(sd_bb100: float, hands: int) -> float:
    """Standard deviation of the total result in big blinds. Grows like sqrt(hands)."""
    _check(sd_bb100=sd_bb100, hands=hands)
    return sd_bb100 * math.sqrt(hands / 100)


def prob_behind_expectation(sd_bb100: float, hands: int, shortfall_bb: float) -> float:
    """P(total result is at least ``shortfall_bb`` below expectation). Tends to 1/2."""
    return normal_cdf(-shortfall_bb / sd_of_total(sd_bb100, hands))


def prob_losing(winrate_bb100: float, sd_bb100: float, hands: int) -> float:
    """P(total result below zero) for a player whose true winrate is ``winrate_bb100``."""
    mean = winrate_bb100 * hands / 100
    return normal_cdf(-mean / sd_of_total(sd_bb100, hands))


def _check(**values: float) -> None:
    for name, value in values.items():
        if value <= 0:
            raise ValueError(f"{name} must be positive, got {value}")
