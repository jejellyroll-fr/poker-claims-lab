"""Decision spots: frequency, EV impact, study priority and concentration.

A **spot** is a class of decisions (position, street, pot type, stack depth,
action history). This module keeps three quantities apart, because claims
about "the spots that matter" often mix them up:

* **frequency**: how often the spot occurs, per 100 hands;
* **conditional loss**: how much EV is lost on average each time it occurs
  (bb per occurrence), against a stated reference policy;
* **impact**: frequency x conditional loss, in bb/100. Only impact can be
  compared across spots, and summed, because the units match.

A study **priority score** adds two more inputs: the share of the loss that
can realistically be recovered and the study time it takes. Those are
assumptions about learning, not measurements of it.

Concentration ("20 % of spots carry 80 % of the loss") is measured with a
cumulative share curve over strata ranked by impact. It is only defined for
non-negative quantities with a positive total; signed quantities must be
split into their positive and negative parts first (see ``signed_parts``).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Hashable, Iterable, Sequence


@dataclass(frozen=True)
class Spot:
    """One stratum of a mutually exclusive spot taxonomy.

    name                  label of the stratum
    frequency_per_100     occurrences per 100 hands
    loss_per_occurrence   average avoidable EV loss each time, in bb (>= 0)
    recoverable_fraction  share of that loss study can realistically recover (assumption)
    study_hours           study time needed to recover it (assumption)
    observations          how many decisions the estimates come from
    """

    name: str
    frequency_per_100: float
    loss_per_occurrence: float
    recoverable_fraction: float = 1.0
    study_hours: float = 1.0
    observations: int | None = None

    def __post_init__(self):
        if self.frequency_per_100 < 0 or self.loss_per_occurrence < 0:
            raise ValueError("frequency and loss must be non-negative")
        if not 0 <= self.recoverable_fraction <= 1:
            raise ValueError("recoverable_fraction must be in [0, 1]")
        if self.study_hours <= 0:
            raise ValueError("study_hours must be positive")

    @property
    def impact_bb100(self) -> float:
        """Avoidable loss in bb per 100 hands: frequency x loss per occurrence."""
        return self.frequency_per_100 * self.loss_per_occurrence

    @property
    def recoverable_bb100(self) -> float:
        return self.impact_bb100 * self.recoverable_fraction

    @property
    def priority(self) -> float:
        """Candidate study priority: recoverable bb/100 per study hour."""
        return self.recoverable_bb100 / self.study_hours


def rank(spots: Iterable[Spot], key: Callable[[Spot], float]) -> list[str]:
    """Spot names, best first, by ``key`` (ties keep the input order)."""
    return [s.name for s in sorted(spots, key=key, reverse=True)]


def aggregate(observations: Iterable[tuple[Hashable, float]], classify: Callable[[Hashable], str]) -> dict[str, float]:
    """Sum per-decision values into strata, checking the taxonomy is a partition.

    ``observations`` are (decision, value) pairs; ``classify`` must return
    exactly one stratum per decision. A decision seen twice is an error: it
    would be counted in two places (for example once on the flop and again in
    an end-to-end gain), which double-counts EV.
    """
    seen: set[Hashable] = set()
    totals: dict[str, float] = {}
    for decision, value in observations:
        if decision in seen:
            raise ValueError(f"decision {decision!r} counted twice")
        seen.add(decision)
        stratum = classify(decision)
        if not isinstance(stratum, str):
            raise ValueError(f"decision {decision!r} has no single stratum")
        totals[stratum] = totals.get(stratum, 0.0) + value
    return totals


def pool_sparse(spots: Sequence[Spot], min_observations: int, name: str = "other") -> list[Spot]:
    """Merge strata with fewer than ``min_observations`` into one pooled stratum.

    The threshold must be pre-registered. Sparse strata have noisy estimates,
    and ranking by noisy estimates exaggerates concentration (the largest
    estimates are the most over-estimated). The pooled stratum keeps the total
    frequency and impact; its loss per occurrence is the frequency-weighted mean.
    """
    keep = [s for s in spots if s.observations is None or s.observations >= min_observations]
    sparse = [s for s in spots if s not in keep]
    if not sparse:
        return list(spots)
    freq = sum(s.frequency_per_100 for s in sparse)
    impact = sum(s.impact_bb100 for s in sparse)
    pooled = Spot(name, freq, impact / freq if freq else 0.0,
                  observations=sum(s.observations or 0 for s in sparse))
    return keep + [pooled]


def concentration_curve(values: Sequence[float]) -> list[tuple[float, float]] | None:
    """Points (share of strata, share of total) with strata ranked largest first.

    Starts at (0, 0) and ends at (1, 1). Returns None when the total is zero:
    "which share of nothing" has no answer. Negative values are rejected; split
    signed values with ``signed_parts`` first.
    """
    if not values:
        raise ValueError("no strata")
    if any(v < 0 or not math.isfinite(v) for v in values):
        raise ValueError("values must be finite and non-negative; use signed_parts for signed values")
    total = sum(values)
    if total == 0:
        return None
    ordered = sorted(values, reverse=True)
    k = len(ordered)
    points, running = [(0.0, 0.0)], 0.0
    for i, v in enumerate(ordered, start=1):
        running += v
        points.append((i / k, running / total))
    return points


def top_share(values: Sequence[float], strata_fraction: float = 0.2) -> float | None:
    """Share of the total carried by the top ``strata_fraction`` of strata.

    Linear interpolation on the concentration curve, so 20 % of 7 strata is
    1.4 strata. None when the total is zero.
    """
    if not 0 < strata_fraction <= 1:
        raise ValueError("strata_fraction must be in (0, 1]")
    curve = concentration_curve(values)
    if curve is None:
        return None
    for (x0, y0), (x1, y1) in zip(curve, curve[1:]):
        if x0 <= strata_fraction <= x1:
            return y0 + (y1 - y0) * (strata_fraction - x0) / (x1 - x0)
    return 1.0  # pragma: no cover - strata_fraction <= 1 always hits a segment


def strata_for_share(values: Sequence[float], share: float = 0.8) -> float | None:
    """Smallest fraction of strata (interpolated) that carries ``share`` of the total."""
    if not 0 < share <= 1:
        raise ValueError("share must be in (0, 1]")
    curve = concentration_curve(values)
    if curve is None:
        return None
    for (x0, y0), (x1, y1) in zip(curve, curve[1:]):
        if y0 <= share <= y1 and y1 > y0:
            return x0 + (x1 - x0) * (share - y0) / (y1 - y0)
    return 1.0  # pragma: no cover


def signed_parts(values: Sequence[float]) -> dict[str, float | list[float]]:
    """Split signed contributions into what is reported separately.

    A concentration curve of signed values is misleading: shares can exceed
    100 % or go negative, and a large gain can hide a large loss. Report the
    net total, and the positive and negative parts each with its own
    denominator.
    """
    positive = [v for v in values if v > 0]
    negative = [-v for v in values if v < 0]
    return {
        "net": sum(values),
        "positive_total": sum(positive),
        "negative_total": sum(negative),
        "positive": positive,
        "negative": negative,
    }


def apparent_top_share_under_noise(strata: int = 20, true_value: float = 1.0, sd: float = 3.0, n: int = 100,
                                   strata_fraction: float = 0.2, trials: int = 2000, seed: int = 5) -> float:
    """Average top-share measured on noisy estimates of EQUAL strata.

    Every stratum has the same true loss, so the true top share equals
    ``strata_fraction``. Each estimate is the mean of ``n`` decisions with
    spread ``sd`` (drawn directly as normal(true, sd / sqrt(n))), clipped at 0
    as a naive analysis of a non-negative loss would do. The excess over
    ``strata_fraction`` is concentration created by noise alone.
    """
    import random

    if strata < 2 or n < 1 or trials < 1 or sd < 0:
        raise ValueError("need at least 2 strata, 1 decision, 1 trial and sd >= 0")
    rng = random.Random(seed)
    total = 0.0
    for _ in range(trials):
        estimates = [max(0.0, rng.gauss(true_value, sd / math.sqrt(n))) for _ in range(strata)]
        share = top_share(estimates, strata_fraction)
        total += share if share is not None else strata_fraction
    return total / trials


# --- Signed EV contributions and their concentration (STAT-004) -------------


def signed_report(values: Sequence[float], strata_fraction: float = 0.2) -> dict[str, float | None]:
    """Concentration of signed per-stratum EV contributions, reported safely.

    * ``net``: total contribution (can be zero or negative);
    * ``positive_total`` / ``negative_total``: the two parts, each its own
      denominator;
    * ``top_share_positive`` / ``top_share_negative``: concentration of each
      part over all strata (None when that part is zero);
    * ``naive_signed_top_share``: top strata's sum divided by the net total,
      the misleading figure: it can exceed 100 % or be undefined (None when
      the net total is zero). Reported only to show why it is not used.
    """
    parts = signed_parts(values)
    k = strata_fraction * len(values)
    ordered = sorted(values, reverse=True)
    whole, frac = int(k), k - int(k)
    top = sum(ordered[:whole]) + (ordered[whole] * frac if whole < len(ordered) and frac else 0.0)
    net = parts["net"]
    return {
        "net": net,
        "positive_total": parts["positive_total"],
        "negative_total": parts["negative_total"],
        # Shares are over ALL strata: "20 % of spots" counts every spot, with
        # the other sign's spots contributing 0 to this part.
        "top_share_positive": top_share([max(0.0, v) for v in values], strata_fraction),
        "top_share_negative": top_share([max(0.0, -v) for v in values], strata_fraction),
        "naive_signed_top_share": top / net if net else None,
    }


def cluster_bootstrap_top_share(records: Sequence[tuple[Hashable, str, float]], strata_fraction: float = 0.2,
                                resamples: int = 1000, confidence: float = 0.9,
                                seed: int = 0) -> tuple[float, float, float]:
    """Top share of positive stratum contributions, with a cluster bootstrap interval.

    ``records`` are (cluster, stratum, contribution) triples: one per decision,
    the cluster being the independent unit (hand, session, player). Clusters
    are resampled with replacement, which keeps the correlation of decisions
    inside a cluster. Returns (estimate, low, high), a percentile interval.
    """
    import random

    if not 0 < confidence < 1 or resamples < 10:
        raise ValueError("confidence must be in (0, 1) and resamples at least 10")
    by_cluster: dict[Hashable, list[tuple[str, float]]] = {}
    for cluster, stratum, value in records:
        by_cluster.setdefault(cluster, []).append((stratum, value))
    clusters = list(by_cluster)
    if len(clusters) < 2:
        raise ValueError("need at least two clusters")
    strata = sorted({s for _, s, _ in records})

    def share(chosen):
        totals = dict.fromkeys(strata, 0.0)
        for c in chosen:
            for stratum, value in by_cluster[c]:
                totals[stratum] += value
        positive = [max(0.0, v) for v in totals.values()]
        result = top_share(positive, strata_fraction)
        return result if result is not None else float("nan")

    rng = random.Random(seed)
    estimate = share(clusters)
    draws = sorted(share([rng.choice(clusters) for _ in clusters]) for _ in range(resamples))
    draws = [d for d in draws if d == d]  # drop resamples with no positive total
    lo = draws[int((1 - confidence) / 2 * (len(draws) - 1))]
    hi = draws[int((1 + confidence) / 2 * (len(draws) - 1))]
    return estimate, lo, hi


def band_verdict(low: float, high: float, band: tuple[float, float] = (0.7, 0.9)) -> str:
    """Compare an interval for the top share with a pre-registered band.

    "consistent" when the whole interval lies inside the band, "outside" when
    it does not touch the band, "inconclusive" otherwise. The band (what
    counts as "about 80 %") must be fixed before the data is seen.
    """
    b_low, b_high = band
    if not 0 <= b_low < b_high <= 1 or low > high:
        raise ValueError("invalid band or interval")
    if b_low <= low and high <= b_high:
        return "consistent"
    if high < b_low or low > b_high:
        return "outside"
    return "inconclusive"


def toy_records(stratum_means: Sequence[float], clusters: int = 300, decisions_per_cluster: int = 20,
                sd: float = 1.0, cluster_sd: float = 0.5, seed: int = 4) -> list[tuple[int, str, float]]:
    """Synthetic decisions: each cluster (session) plays strata uniformly at random.

    Contribution of a decision = its stratum's mean + a session effect + noise.
    Used by examples/stat004_spot_ev_concentration.py and its tests.
    """
    import random

    rng = random.Random(seed)
    names = [f"S{i + 1}" for i in range(len(stratum_means))]
    out = []
    for c in range(clusters):
        shift = rng.gauss(0, cluster_sd)
        for _ in range(decisions_per_cluster):
            i = rng.randrange(len(names))
            out.append((c, names[i], stratum_means[i] + shift + rng.gauss(0, sd)))
    return out
