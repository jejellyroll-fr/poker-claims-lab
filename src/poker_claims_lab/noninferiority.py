"""Non-inferiority and equivalence tests for heuristic generalisation (HEUR-001).

Question: does a heuristic lose about as much on new spots (the *hold-out*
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

Study designs (issue #22)
-------------------------

Three designs are kept apart explicitly, because their standard errors are
not interchangeable:

* **independent** -- every development decision is unrelated to every
  hold-out decision. ``summarise(losses)``; decisions are their own clusters.
* **clustered** -- decisions sharing a board, hand, session or player are
  correlated, so they are summed per cluster before squaring.
  ``summarise(losses, clusters)``; the number of *clusters*, not the number
  of decisions, drives the uncertainty.
* **paired** -- each hold-out decision is matched to its development
  counterpart on the same board or configuration, and the analysis is on the
  per-pair difference. ``summarise_paired(development, holdout)`` returns a
  summary of those differences, to be judged with ``assess_paired``.
  ``assess`` refuses paired summaries: combining two marginal standard
  errors would ignore the pairing and overstate or understate the
  uncertainty.

Small samples
-------------

Standard errors are cluster robust (CRVE). With few clusters the normal
approximation is too optimistic, so bounds use a Student-t critical value
with ``min(df) = min(clusters) - 1`` -- conservative when the two sets have
different sizes. Below ``MIN_CLUSTERS`` clusters or ``MIN_DECISIONS``
decisions the verdict is *inconclusive*, never *supported*: no significance
test can rescue a study that carries too little information. Lowering those
floors is a design choice that must be pre-registered, and is passed as
``min_clusters`` / ``min_decisions``.

A wild cluster bootstrap would be the next refinement when clusters are few
**and** very unequal in size; it is not implemented here, and the t-based
bound is documented as approximate in that case. Multiway clustering
(decisions sharing both a board and a player) needs one label per crossed
factor and a multiway variance estimator, which this module does not
provide: the caller must use the coarser single factor and say so.

Losses are EV losses against a baseline policy, one number per evaluated
decision (positive = the heuristic loses chips). The normal approximation is
used for the sampling distribution; standard errors can be cluster-aware.
Everything here is standard library only.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from functools import lru_cache
from typing import Hashable, Sequence

from .stats import normal_cdf, z_for_confidence

#: Outcome classes of the degradation test.
NON_INFERIOR = "non-inferior"      # upper bound of the degradation < delta
EXCEEDS_MARGIN = "exceeds-margin"  # lower bound of the degradation > delta
INCONCLUSIVE = "inconclusive"      # the interval straddles (or touches) delta

#: Outcome classes of the absolute-loss ceiling.
BELOW_CEILING = "below-ceiling"
ABOVE_CEILING = "above-ceiling"

#: Study designs. The summary carries one, and ``assess`` checks them.
DESIGNS = ("independent", "paired", "clustered")

#: Minimum information for a verdict that can be *supported*. Pre-register
#: any change; the defaults are deliberately conservative.
MIN_CLUSTERS = 10
MIN_DECISIONS = 30


@dataclass(frozen=True)
class Summary:
    """Mean loss of one set, its standard error and how much information it holds.

    ``clusters`` is the number of independent units the standard error is
    based on: decisions for an independent design, clusters for a clustered
    one, pairs for a paired one.
    """

    mean: float
    se: float
    n: int
    clusters: int
    design: str = "independent"

    @property
    def df(self) -> int:
        """Degrees of freedom of the cluster-level t approximation."""
        return max(self.clusters - 1, 1)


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
    df: int = 0                 # degrees of freedom used for the critical value
    critical: float = 0.0       # t critical value actually used
    design: str = "independent"
    information: str = "ok"     # "ok" or why the study carries too little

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

    @property
    def two_sided_interval(self) -> tuple[float, float]:
        """Two-sided (1 - alpha) interval for the degradation, for reporting coverage."""
        half = t_critical(self.df, self.alpha / 2) * self.degradation_se
        return self.degradation - half, self.degradation + half


# --- Student-t quantile, standard library only -----------------------------


def _betacf(a: float, b: float, x: float) -> float:
    """Continued fraction of the incomplete beta function (Lentz's method)."""
    maxit, eps, fpmin = 300, 3e-14, 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, maxit + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def _betainc(a: float, b: float, x: float) -> float:
    """Regularised incomplete beta function I_x(a, b)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    log_front = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x)
    front = math.exp(log_front)
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1.0 - x) / b


def student_t_sf(t: float, df: float) -> float:
    """P(T > t) for a Student-t distribution with ``df`` degrees of freedom."""
    if df <= 0:
        raise ValueError("df must be positive")
    if t < 0:
        return 1.0 - student_t_sf(-t, df)
    if t == 0:
        return 0.5
    return 0.5 * _betainc(df / 2.0, 0.5, df / (df + t * t))


@lru_cache(maxsize=1024)
def t_critical(df: float, alpha: float) -> float:
    """One-sided critical value: t such that P(T > t) = ``alpha``.

    Bisection on the survival function, accurate to about 1e-9 for
    ``1 <= df <= 200`` and any ``0 < alpha < 0.5``. Cached: the simulation
    tests call it thousands of times with the same arguments.
    """
    if df <= 0:
        raise ValueError("df must be positive")
    if not 0 < alpha < 0.5:
        raise ValueError("alpha must be in (0, 0.5)")
    lo, hi = 0.0, 1e4
    for _ in range(200):
        mid = (lo + hi) / 2
        if student_t_sf(mid, df) > alpha:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def one_sided_z(alpha: float) -> float:
    """z such that P(Z > z) = alpha. Kept for the normal-approximation helpers."""
    if not 0 < alpha < 0.5:
        raise ValueError("alpha must be in (0, 0.5)")
    return z_for_confidence(1 - 2 * alpha)


def one_sided_t(df: float, alpha: float) -> float:
    """t such that P(T > t) = alpha; the probe to use with few clusters."""
    return t_critical(df, alpha)


# --- Summaries --------------------------------------------------------------


def _check_losses(losses: Sequence[float]) -> None:
    if len(losses) < 2:
        raise ValueError("need at least two losses")
    if any(not math.isfinite(x) for x in losses):
        raise ValueError("losses must be finite")


def summarise(losses: Sequence[float], clusters: Sequence[Hashable] | None = None,
              design: str | None = None) -> Summary:
    """Mean and standard error of per-decision losses.

    With ``clusters`` (one label per loss), the standard error is cluster
    robust: decisions sharing a label (same hand, same board...) are allowed
    to be correlated, and the variance is computed over cluster totals.
    With one decision per cluster it equals the usual standard error
    s / sqrt(n).

    ``design`` defaults to ``"independent"`` without clusters and
    ``"clustered"`` with them; a paired summary must go through
    ``summarise_paired`` so that ``assess`` can tell the designs apart.
    """
    losses = list(losses)
    _check_losses(losses)
    if clusters is None:
        clusters = list(range(len(losses)))
        design = design or "independent"
    else:
        clusters = list(clusters)
        design = design or "clustered"
    if design not in DESIGNS:
        raise ValueError(f"design {design!r} not in {DESIGNS}")
    if design == "paired":
        raise ValueError("use summarise_paired for paired data, not summarise(design='paired')")
    return _summary(losses, clusters, design)


def _summary(losses: list[float], clusters: list[Hashable], design: str) -> Summary:
    """Cluster-robust mean and standard error, with the design already settled."""
    n = len(losses)
    if len(clusters) != n:
        raise ValueError("one cluster label per loss")
    mean = sum(losses) / n
    totals: dict[Hashable, float] = {}
    for x, g in zip(losses, clusters):
        totals[g] = totals.get(g, 0.0) + (x - mean)
    g_count = len(totals)
    if g_count < 2:
        raise ValueError("need at least two clusters")
    variance = sum(t * t for t in totals.values()) / (n * n) * g_count / (g_count - 1)
    return Summary(mean, math.sqrt(variance), n, g_count, design)


def summarise_paired(development: Sequence[float], holdout: Sequence[float],
                     pairs: Sequence[Hashable] | None = None) -> Summary:
    """Summary of the per-pair differences ``holdout_i - development_i``.

    The two sets must be matched one for one: each hold-out decision is
    compared with its own development counterpart (same board family, same
    configuration). Passing unmatched sets here silently invalidates the
    margin test, so the lengths must agree.

    ``pairs`` groups repeated differences of a shared board into clusters;
    without it every pair is its own cluster.
    """
    development, holdout = list(development), list(holdout)
    if len(development) != len(holdout):
        raise ValueError("paired design needs one hold-out value per development value")
    if len(development) < 2:
        raise ValueError("need at least two pairs")
    if any(not math.isfinite(x) for x in development + holdout):
        raise ValueError("losses must be finite")
    differences = [h - d for d, h in zip(development, holdout)]
    if pairs is not None:
        pairs = list(pairs)
        if len(pairs) != len(differences):
            raise ValueError("one pair label per difference")
        return _summary(differences, pairs, "paired")
    return _summary(differences, list(range(len(differences))), "paired")


# --- Assessment -------------------------------------------------------------


def _information_problems(development: Summary, holdout: Summary,
                          min_clusters: int, min_decisions: int) -> str:
    problems = []
    if development.clusters < min_clusters or holdout.clusters < min_clusters:
        problems.append(
            f"{development.clusters} / {holdout.clusters} clusters"
            f" < {min_clusters} pre-registered minimum"
        )
    if development.n < min_decisions or holdout.n < min_decisions:
        problems.append(f"{min(development.n, holdout.n)} decisions < {min_decisions} pre-registered minimum")
    return "ok" if not problems else "insufficient: " + "; ".join(problems)


def _validate_test_inputs(margin: float, ceiling: float, alpha: float, comparisons: int) -> float:
    if not math.isfinite(margin) or margin <= 0:
        raise ValueError("margin must be finite and positive")
    if not math.isfinite(ceiling) or ceiling <= 0:
        raise ValueError("ceiling must be finite and positive")
    if not 0 < alpha < 0.5:
        raise ValueError("alpha must be in (0, 0.5)")
    if comparisons < 1:
        raise ValueError("comparisons must be at least 1")
    a = alpha / comparisons
    if not 0 < a < 0.5:
        raise ValueError("alpha / comparisons must be in (0, 0.5)")
    return a


def _check_summary(s: Summary, where: str) -> None:
    if not math.isfinite(s.mean) or not math.isfinite(s.se):
        raise ValueError(f"{where}: mean and standard error must be finite")
    if s.se < 0:
        raise ValueError(f"{where}: standard error cannot be negative")
    if s.n < 2 or s.clusters < 2:
        raise ValueError(f"{where}: need at least two decisions and two clusters")
    if s.design not in DESIGNS:
        raise ValueError(f"{where}: design {s.design!r} not in {DESIGNS}")


def assess(
    development: Summary,
    holdout: Summary,
    margin: float,
    ceiling: float,
    alpha: float = 0.05,
    comparisons: int = 1,
    min_clusters: int = MIN_CLUSTERS,
    min_decisions: int = MIN_DECISIONS,
) -> Assessment:
    """Pre-registered non-inferiority test of the degradation, plus the ceiling.

    H0: degradation >= margin   against   H1: degradation < margin.
    H1 is accepted when the one-sided (1 - alpha') upper bound is strictly
    below ``margin``, where alpha' = alpha / comparisons (Bonferroni, for
    several heuristics or subgroups tested at once). A bound equal to the
    margin is not enough.

    The bounds use a Student-t critical value with
    ``df = min(development.df, holdout.df)``, which is conservative when the
    two sets differ in size. Paired data must go through ``assess_paired``.
    """
    _check_summary(development, "development")
    _check_summary(holdout, "holdout")
    if development.design == "paired" or holdout.design == "paired":
        raise ValueError("paired summaries need assess_paired, not assess")
    a = _validate_test_inputs(margin, ceiling, alpha, comparisons)
    df = min(development.df, holdout.df)
    information = _information_problems(development, holdout, min_clusters, min_decisions)
    degradation = holdout.mean - development.mean
    se = math.hypot(development.se, holdout.se)
    return _build(degradation, se, df, holdout, margin, ceiling, a, information,
                  design="clustered" if "clustered" in (development.design, holdout.design) else "independent")


def assess_paired(
    paired: Summary,
    holdout: Summary,
    margin: float,
    ceiling: float,
    alpha: float = 0.05,
    comparisons: int = 1,
    min_pairs: int = MIN_CLUSTERS,
    min_decisions: int = MIN_DECISIONS,
) -> Assessment:
    """Non-inferiority test on per-pair differences (``summarise_paired``).

    ``paired.mean`` is the degradation, and its own standard error is used;
    the hold-out summary supplies the level for the absolute ceiling. The
    degrees of freedom come from the number of pairs (or pair clusters).
    """
    _check_summary(paired, "paired differences")
    _check_summary(holdout, "holdout")
    if paired.design != "paired":
        raise ValueError("assess_paired needs a summary from summarise_paired")
    if holdout.design == "paired":
        raise ValueError("the hold-out level must be summarised on its own decisions")
    a = _validate_test_inputs(margin, ceiling, alpha, comparisons)
    information = _information_problems(paired, holdout, min_pairs, min_decisions)
    df = min(paired.df, holdout.df)
    return _build(paired.mean, paired.se, df, holdout, margin, ceiling, a, information, design="paired")


def _build(degradation: float, se: float, df: int, holdout: Summary, margin: float, ceiling: float,
           alpha: float, information: str, design: str) -> Assessment:
    t = t_critical(df, alpha)
    upper, lower = degradation + t * se, degradation - t * se
    if information != "ok":
        outcome = INCONCLUSIVE  # too little information can never support generalisation
    elif upper < margin:
        outcome = NON_INFERIOR
    elif lower > margin:
        outcome = EXCEEDS_MARGIN
    else:
        outcome = INCONCLUSIVE
    h_upper, h_lower = holdout.mean + t * holdout.se, holdout.mean - t * holdout.se
    if h_upper < ceiling:
        ceiling_outcome = BELOW_CEILING
    elif h_lower > ceiling:
        ceiling_outcome = ABOVE_CEILING
    else:
        ceiling_outcome = INCONCLUSIVE
    return Assessment(
        degradation=degradation,
        degradation_se=se,
        upper=upper,
        lower=lower,
        margin=margin,
        degradation_outcome=outcome,
        holdout_upper=h_upper,
        holdout_lower=h_lower,
        ceiling=ceiling,
        ceiling_outcome=ceiling_outcome,
        alpha=alpha,
        df=df,
        critical=t,
        design=design,
        information=information,
    )


def equivalent(development: Summary, holdout: Summary, margin: float, alpha: float = 0.05) -> bool:
    """Two one-sided tests (TOST): is the degradation inside (-margin, +margin)?

    Use this when the claim is "no difference either way", not "not worse".
    Equivalent to the two-sided confidence interval lying strictly inside the
    margins; the Student-t critical value keeps the size honest with few
    clusters.
    """
    _check_summary(development, "development")
    _check_summary(holdout, "holdout")
    if development.design == "paired" or holdout.design == "paired":
        raise ValueError("paired summaries need equivalent_paired")
    if not math.isfinite(margin) or margin <= 0:
        raise ValueError("margin must be finite and positive")
    df = min(development.df, holdout.df)
    t = t_critical(df, alpha)
    d = holdout.mean - development.mean
    se = math.hypot(development.se, holdout.se)
    return -margin < d - t * se and d + t * se < margin


def equivalent_paired(paired: Summary, margin: float, alpha: float = 0.05) -> bool:
    """TOST on paired differences (``summarise_paired``)."""
    _check_summary(paired, "paired differences")
    if paired.design != "paired":
        raise ValueError("equivalent_paired needs a summary from summarise_paired")
    if not math.isfinite(margin) or margin <= 0:
        raise ValueError("margin must be finite and positive")
    t = t_critical(paired.df, alpha)
    return -margin < paired.mean - t * paired.se and paired.mean + t * paired.se < margin


def naive_not_significantly_worse(development: Summary, holdout: Summary, alpha: float = 0.05) -> bool:
    """The criterion HEUR-001 used to state: hold-out loss not significantly larger.

    Kept to show why it is wrong: it passes whenever the study is too small.
    Uses the normal approximation, as the old rule did.
    """
    z = one_sided_z(alpha)
    d = holdout.mean - development.mean
    se = math.hypot(development.se, holdout.se)
    return d - z * se <= 0


# --- Power planning (normal approximation, design effect included) ----------


def power_non_inferiority(sd: float, n_per_set: int, margin: float, true_degradation: float = 0.0,
                          alpha: float = 0.05, design_effect: float = 1.0) -> float:
    """Probability of concluding non-inferiority, with equal set sizes.

    ``sd`` is the spread of one decision and ``design_effect`` multiplies the
    variance to account for clustering (roughly ``1 + (m - 1) * ICC`` for
    clusters of ``m`` decisions). The normal approximation is used here on
    purpose: power planning is done before the cluster count is known.
    """
    if sd <= 0 or n_per_set < 2:
        raise ValueError("sd must be positive and n_per_set at least 2")
    if design_effect < 1:
        raise ValueError("design_effect must be at least 1")
    se = sd * math.sqrt(2 * design_effect / n_per_set)
    return normal_cdf((margin - true_degradation) / se - one_sided_z(alpha))


def n_per_set_for_power(sd: float, margin: float, true_degradation: float = 0.0, alpha: float = 0.05,
                        power: float = 0.8, design_effect: float = 1.0) -> int:
    """Decisions needed in each set to reach ``power`` (normal approximation)."""
    if not 0.5 < power < 1:
        raise ValueError("power must be in (0.5, 1)")
    if design_effect < 1:
        raise ValueError("design_effect must be at least 1")
    gap = margin - true_degradation
    if gap <= 0:
        raise ValueError("the true degradation must be below the margin")
    z = one_sided_z(alpha) + z_for_confidence(2 * power - 1)
    return math.ceil(2 * design_effect * (z * sd / gap) ** 2)


# --- Seeded toy scenarios (examples/heur001_noninferiority.py, tests) --------

TOY_MARGIN, TOY_CEILING, TOY_ALPHA, TOY_SD = 0.05, 0.30, 0.05, 0.25


def toy_paired_scenario(seed: int = 2027) -> tuple[Summary, Summary, Summary]:
    """40 boards x 25 matched decisions, paired within each board.

    The hold-out repetition of a board keeps the board's shift, so the two
    sets are correlated: pairing removes that shared shift, which is exactly
    what an independent analysis would leave in the standard error.
    """
    import random

    rng = random.Random(seed)
    development, holdout, pairs = [], [], []
    for board in range(40):
        shift = rng.gauss(0, 0.20)
        for _ in range(25):
            development.append(rng.gauss(0.10 + shift, TOY_SD))
            holdout.append(rng.gauss(0.12 + shift, TOY_SD))
            pairs.append(board)
    return (
        summarise_paired(development, holdout, pairs),
        summarise(holdout, pairs),
        summarise(development, pairs),
    )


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
