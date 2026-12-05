"""Non-inferiority and equivalence tests for heuristic generalisation (HEUR-001).

Question: does a heuristic lose about as little on new spots (the *hold-out*
set) as on the spots it was designed on (the *development* set)?

"The hold-out loss is not significantly larger" does **not** answer it: a
small study is almost never significant, so a bad heuristic would pass. The
answer needs a pre-registered **margin** ``delta``: the largest degradation
that would not matter in practice, in explicit units (for example bb per
decision). The heuristic is *non-inferior* when the upper confidence bound
of the degradation is below ``delta``.

A separate pre-registered **ceiling** guards against a heuristic that is
equally bad on both sets: low degradation is not enough if the hold-out loss
itself is too high.

Losses are EV losses against a baseline policy, one number per evaluated
decision (positive = the heuristic loses chips). The normal approximation is
used throughout; standard errors can be cluster-aware (decisions from the
same hand or board are not independent).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Hashable, Sequence

from .stats import normal_cdf, z_for_confidence

#: Outcome classes of the degradation test.
NON_INFERIOR = "non-inferior"      # upper bound of the degradation < delta
EXCEEDS_MARGIN = "exceeds-margin"  # lower bound of the degradation > delta
INCONCLUSIVE = "inconclusive"      # the interval straddles (or touches) delta

#: Outcome classes of the absolute-loss ceiling.
BELOW_CEILING = "below-ceiling"
ABOVE_CEILING = "above-ceiling"


@dataclass(frozen=True)
class Summary:
    """Mean loss of one set and its standard error."""

    mean: float
    se: float
    n: int
    clusters: int


@dataclass(frozen=True)
class Assessment:
    degradation: float          # hold-out mean - development mean
    degradation_se: float
    upper: float                # one-sided upper confidence bound of the degradation
    lower: float                # one-sided lower confidence bound of the degradation
    margin: float
    degradation_outcome: str    # NON_INFERIOR | EXCEEDS_MARGIN | INCONCLUSIVE
    holdout_upper: float        # one-sided upper bound of the hold-out loss
    holdout_lower: float
    ceiling: float
    ceiling_outcome: str        # BELOW_CEILING | ABOVE_CEILING | INCONCLUSIVE
    alpha: float                # per-comparison level after the multiplicity correction

    @property
    def supported(self) -> bool:
        """Generalises within the margin AND stays under the absolute ceiling."""
        return self.degradation_outcome == NON_INFERIOR and self.ceiling_outcome == BELOW_CEILING

    @property
    def verdict(self) -> str:
        if self.supported:
            return "supported within margin"
        if self.degradation_outcome == EXCEEDS_MARGIN or self.ceiling_outcome == ABOVE_CEILING:
            return "fails"
        return "inconclusive"


def summarise(losses: Sequence[float], clusters: Sequence[Hashable] | None = None) -> Summary:
    """Mean and standard error of per-decision losses.

    With ``clusters`` (one label per loss), the standard error is cluster
    robust: decisions sharing a label (same hand, same board...) are allowed
    to be correlated. With one decision per cluster it equals the usual
    standard error s / sqrt(n).
    """
    n = len(losses)
    if n < 2:
        raise ValueError("need at least two losses")
    if any(not math.isfinite(x) for x in losses):
        raise ValueError("losses must be finite")
    mean = sum(losses) / n
    if clusters is None:
        clusters = range(n)
    if len(clusters) != n:
        raise ValueError("one cluster label per loss")
    totals: dict[Hashable, float] = {}
    for x, g in zip(losses, clusters):
        totals[g] = totals.get(g, 0.0) + (x - mean)
    g_count = len(totals)
    if g_count < 2:
        raise ValueError("need at least two clusters")
    variance = sum(t * t for t in totals.values()) / (n * n) * g_count / (g_count - 1)
    return Summary(mean, math.sqrt(variance), n, g_count)


def one_sided_z(alpha: float) -> float:
    """z such that P(Z > z) = alpha."""
    if not 0 < alpha < 0.5:
        raise ValueError("alpha must be in (0, 0.5)")
    return z_for_confidence(1 - 2 * alpha)


def assess(
    development: Summary,
    holdout: Summary,
    margin: float,
    ceiling: float,
    alpha: float = 0.05,
    comparisons: int = 1,
) -> Assessment:
    """Pre-registered non-inferiority test of the degradation, plus the ceiling.

    H0: degradation >= margin   against   H1: degradation < margin.
    H1 is accepted when the one-sided (1 - alpha') upper bound is strictly
    below ``margin``, where alpha' = alpha / comparisons (Bonferroni, for
    several heuristics or subgroups tested at once). A bound equal to the
    margin is not enough.
    """
    if margin <= 0 or ceiling <= 0:
        raise ValueError("margin and ceiling must be positive")
    if comparisons < 1:
        raise ValueError("comparisons must be at least 1")
    a = alpha / comparisons
    z = one_sided_z(a)
    d = holdout.mean - development.mean
    se = math.hypot(development.se, holdout.se)
    upper, lower = d + z * se, d - z * se
    if upper < margin:
        outcome = NON_INFERIOR
    elif lower > margin:
        outcome = EXCEEDS_MARGIN
    else:
        outcome = INCONCLUSIVE
    h_upper, h_lower = holdout.mean + z * holdout.se, holdout.mean - z * holdout.se
    if h_upper < ceiling:
        ceiling_outcome = BELOW_CEILING
    elif h_lower > ceiling:
        ceiling_outcome = ABOVE_CEILING
    else:
        ceiling_outcome = INCONCLUSIVE
    return Assessment(d, se, upper, lower, margin, outcome, h_upper, h_lower, ceiling, ceiling_outcome, a)


def equivalent(development: Summary, holdout: Summary, margin: float, alpha: float = 0.05) -> bool:
    """Two one-sided tests (TOST): is the degradation inside (-margin, +margin)?

    Use this when the claim is "no difference either way", not "not worse".
    Equivalent to the (1 - 2 alpha) confidence interval lying strictly inside
    the margins.
    """
    if margin <= 0:
        raise ValueError("margin must be positive")
    z = one_sided_z(alpha)
    d = holdout.mean - development.mean
    se = math.hypot(development.se, holdout.se)
    return -margin < d - z * se and d + z * se < margin


def naive_not_significantly_worse(development: Summary, holdout: Summary, alpha: float = 0.05) -> bool:
    """The criterion HEUR-001 used to state: hold-out loss not significantly larger.

    Kept to show why it is wrong: it passes whenever the study is too small.
    """
    z = one_sided_z(alpha)
    d = holdout.mean - development.mean
    se = math.hypot(development.se, holdout.se)
    return d - z * se <= 0


def power_non_inferiority(sd: float, n_per_set: int, margin: float, true_degradation: float = 0.0,
                          alpha: float = 0.05) -> float:
    """Probability of concluding non-inferiority, with equal set sizes and losses of spread ``sd``."""
    if sd <= 0 or n_per_set < 2:
        raise ValueError("sd must be positive and n_per_set at least 2")
    se = sd * math.sqrt(2 / n_per_set)
    return normal_cdf((margin - true_degradation) / se - one_sided_z(alpha))


def n_per_set_for_power(sd: float, margin: float, true_degradation: float = 0.0, alpha: float = 0.05,
                        power: float = 0.8) -> int:
    """Decisions needed in each set to reach ``power`` (independent decisions)."""
    if not 0.5 < power < 1:
        raise ValueError("power must be in (0.5, 1)")
    gap = margin - true_degradation
    if gap <= 0:
        raise ValueError("the true degradation must be below the margin")
    z = one_sided_z(alpha) + z_for_confidence(2 * power - 1)
    return math.ceil(2 * (z * sd / gap) ** 2)


# --- Seeded toy scenarios (examples/heur001_noninferiority.py, tests) --------

TOY_MARGIN, TOY_CEILING, TOY_ALPHA, TOY_SD = 0.05, 0.30, 0.05, 0.25


def toy_scenarios(seed: int = 2026) -> dict[str, tuple[Summary, Summary]]:
    """Synthetic development / hold-out losses for the HEUR-001 toy example.

    Losses are normal with spread TOY_SD bb/decision. Scenario 5 adds a
    per-board shift shared by the 100 decisions of each of 40 boards, and is
    summarised twice: ignoring the boards, then with board clusters.
    """
    import random

    rng = random.Random(seed)

    def plain(n, mean):
        return summarise([rng.gauss(mean, TOY_SD) for _ in range(n)])

    def boards(count, per_board, mean, board_sd):
        values, labels = [], []
        for b in range(count):
            shift = rng.gauss(0, board_sd)
            for _ in range(per_board):
                values.append(rng.gauss(mean + shift, TOY_SD))
                labels.append(b)
        return values, labels

    out = {
        "1 well powered, small degradation": (plain(4000, 0.10), plain(4000, 0.11)),
        "2 underpowered": (plain(30, 0.10), plain(30, 0.18)),
        "3 clearly worse on new spots": (plain(4000, 0.10), plain(4000, 0.25)),
        "4 equally bad on both sets": (plain(4000, 0.60), plain(4000, 0.60)),
    }
    dev_v, dev_g = boards(40, 100, 0.10, 0.25)
    hold_v, hold_g = boards(40, 100, 0.10, 0.25)
    out["5a 40 boards, boards ignored"] = (summarise(dev_v), summarise(hold_v))
    out["5b 40 boards, board clusters"] = (summarise(dev_v, dev_g), summarise(hold_v, hold_g))
    return out
