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

Estimand and undefined outcomes
-------------------------------

The estimand of ``concentration_curve``/``top_share`` is the share of the
total carried by the top fraction of strata, after ranking the strata. For a
sample whose total is zero -- all losses zero, or as many gains as losses --
it is **undefined**, not zero and not one: "which share of nothing" has no
answer. Functions return ``None`` (or a result with ``status == "undefined"``)
instead of guessing.

Bootstrap assumptions
---------------------

``cluster_bootstrap_top_share`` resamples whole clusters (hands, sessions,
players) with replacement, which is what keeps decisions inside a cluster
correlated. It assumes:

* clusters are exchangeable and independent of one another;
* the taxonomy is fixed before the data is seen;
* the per-stratum total is a sum of decision-level contributions, and only
  its sign pattern can change the estimand (a stratum total <= 0 counts as 0
  in the positive part).

A resample in which every stratum total is <= 0 carries no information about
the share and is reported separately. Excluding those resamples conditions
the interval on the resample containing positive mass, so the function
reports how many were excluded and refuses an interval when the defined
fraction falls below a pre-specified minimum (``min_valid_fraction``).

Ranking-induced bias
--------------------

Ranking strata by *estimated* impact overstates concentration, because the
strata whose noise happened to be largest are selected as the "top" ones.
The bias grows with the noise, i.e. with fewer decisions per stratum, with a
finer taxonomy, and with ties broken arbitrarily; it shrinks only as the
estimates get precise. ``apparent_top_share_under_noise`` quantifies it for
equal strata. It is not a reason to distrust a large estimated share on a
large sample; it is a reason never to report one without an interval and a
pre-registered grouping.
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
        for name in ("frequency_per_100", "loss_per_occurrence", "recoverable_fraction", "study_hours"):
            value = getattr(self, name)
            if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
                raise ValueError(f"{name} must be a finite number, got {value!r}")
        if self.frequency_per_100 < 0 or self.loss_per_occurrence < 0:
            raise ValueError("frequency and loss must be non-negative")
        if not 0 <= self.recoverable_fraction <= 1:
            raise ValueError("recoverable_fraction must be in [0, 1]")
        if self.study_hours <= 0:
            raise ValueError("study_hours must be positive")
        if self.observations is not None and (not isinstance(self.observations, int) or self.observations < 0):
            raise ValueError("observations must be a non-negative integer or None")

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
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
            raise ValueError(f"decision {decision!r} has a non-finite value {value!r}")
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
    if not isinstance(min_observations, int) or isinstance(min_observations, bool) or min_observations < 0:
        raise ValueError("min_observations must be a non-negative integer")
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
    for value in values:
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
            raise ValueError(f"contribution {value!r} is not finite")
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
    for name, value in (("true_value", true_value), ("sd", sd)):
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
            raise ValueError(f"{name} must be a finite number, got {value!r}")
    if not (math.isfinite(strata_fraction) and 0 < strata_fraction <= 1):
        raise ValueError("strata_fraction must be in (0, 1]")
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
    if not values:
        raise ValueError("no strata")
    for value in values:
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
            raise ValueError(f"contribution {value!r} is not finite; concentration needs real numbers")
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


#: Status of a bootstrap estimate. ``undefined`` means no interval is reported.
DEFINED = "defined"
UNDEFINED = "undefined"

#: Default minimum share of resamples that must carry a positive total before an
#: interval is reported. Pre-specify it: with the default, an interval is given
#: only if at most 10 % of the resamples were undefined.
DEFAULT_MIN_VALID_FRACTION = 0.9


@dataclass(frozen=True)
class BootstrapTopShare:
    """Concentration estimate with its interval, and the counts behind it.

    The estimand is the share of the total **positive part** of the stratum
    totals carried by the top ``strata_fraction`` of strata: a stratum whose
    total is <= 0 counts as 0 in the numerator and the denominator. It is
    undefined when the sample has no positive contribution at all.

    The interval is a percentile interval over the *valid* resamples only, so
    it is conditional on a resample containing positive mass. ``invalid``
    counts the resamples that did not, ``valid_fraction`` reports the
    conditioning and ``min_valid_fraction`` is the pre-specified threshold
    below which no interval is reported. ``estimate`` is computed on the
    original sample and is available even when no interval is.

    For convenience the object still unpacks as the old 3-tuple
    ``(estimate, low, high)``; ``low`` and ``high`` are ``None`` when the
    interval is undefined, so unpacking must be followed by a check of
    ``defined`` (or of ``None``) before using them.
    """

    estimate: float | None
    low: float | None
    high: float | None
    resamples: int
    valid_resamples: int
    invalid_resamples: int
    clusters: int
    strata: int
    confidence: float
    min_valid_fraction: float
    status: str
    reason: str = ""

    @property
    def defined(self) -> bool:
        """True when both endpoints were estimated."""
        return self.status == DEFINED and self.low is not None and self.high is not None

    @property
    def valid_fraction(self) -> float:
        return self.valid_resamples / self.resamples if self.resamples else 0.0

    @property
    def interval(self) -> tuple[float, float] | None:
        return (self.low, self.high) if self.defined else None

    @property
    def conditioning(self) -> str:
        """What excluding undefined resamples implies for the interval."""
        if self.invalid_resamples == 0:
            return "none: every resample had a positive total"
        return (
            f"the interval is conditional on the {self.valid_resamples} of {self.resamples} resamples "
            f"that had a positive total; {self.invalid_resamples} undefined resamples were excluded"
        )

    def as_tuple(self) -> tuple[float | None, float | None, float | None]:
        """Legacy ``(estimate, low, high)`` view."""
        return (self.estimate, self.low, self.high)

    def __iter__(self):
        return iter(self.as_tuple())


def _check_fraction(name: str, value: float, *, upper_open: bool = False) -> float:
    if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number, got {value!r}")
    ok = 0 < value < 1 if upper_open else 0 < value <= 1
    if not ok:
        raise ValueError(f"{name} must be in (0, 1{')' if upper_open else ']'})")
    return float(value)


def cluster_bootstrap_top_share(records: Sequence[tuple[Hashable, str, float]], strata_fraction: float = 0.2,
                                resamples: int = 1000, confidence: float = 0.9, seed: int = 0,
                                min_valid_fraction: float = DEFAULT_MIN_VALID_FRACTION) -> BootstrapTopShare:
    """Top share of positive stratum contributions, with a cluster bootstrap interval.

    ``records`` are (cluster, stratum, contribution) triples: one per decision,
    the cluster being the independent unit (hand, session, player). Clusters
    are resampled with replacement, which keeps the correlation of decisions
    inside a cluster.

    Returns a ``BootstrapTopShare``: the estimate, the percentile interval
    when it is defined, and the valid/invalid resample counts. A resample with
    no positive total is **invalid**, not a zero: it is counted, reported, and
    a pre-specified ``min_valid_fraction`` decides whether an interval may be
    reported from the remaining, conditional draws. Non-finite contributions,
    fewer than two clusters, fewer than two strata and invalid parameters
    raise ``ValueError`` instead of producing a number.
    """
    import random

    if not isinstance(resamples, int) or isinstance(resamples, bool) or resamples < 10:
        raise ValueError("resamples must be an integer, at least 10")
    confidence = _check_fraction("confidence", confidence, upper_open=True)
    strata_fraction = _check_fraction("strata_fraction", strata_fraction)
    min_valid_fraction = _check_fraction("min_valid_fraction", min_valid_fraction)

    records = list(records)
    if not records:
        raise ValueError("no records")
    by_cluster: dict[Hashable, list[tuple[str, float]]] = {}
    for record in records:
        try:
            cluster, stratum, value = record
        except (TypeError, ValueError):
            raise ValueError("each record must be a (cluster, stratum, contribution) triple") from None
        if not isinstance(stratum, str) or not stratum:
            raise ValueError("stratum labels must be non-empty strings")
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
            raise ValueError(f"contribution {value!r} is not finite")
        by_cluster.setdefault(cluster, []).append((stratum, float(value)))
    clusters = list(by_cluster)
    strata = sorted({s for _, s, _ in records})
    if len(clusters) < 2:
        raise ValueError("need at least two clusters: decisions inside one cluster are not independent")

    def result(est, low, high, status, reason="", valid=0):
        return BootstrapTopShare(est, low, high, resamples, valid, resamples - valid, len(clusters), len(strata),
                                 confidence, min_valid_fraction, status, reason)

    if len(strata) < 2:
        return result(None, None, None, UNDEFINED,
                      "a single stratum cannot show concentration: at least two strata are needed")

    def share(chosen) -> float | None:
        """Top share of the positive part, or None when the total is <= 0."""
        totals = dict.fromkeys(strata, 0.0)
        for c in chosen:
            for stratum, value in by_cluster[c]:
                totals[stratum] += value
        positive = [max(0.0, v) for v in totals.values()]
        return top_share(positive, strata_fraction)

    rng = random.Random(seed)
    estimate = share(clusters)
    draws = [share([rng.choice(clusters) for _ in clusters]) for _ in range(resamples)]
    valid = sorted(d for d in draws if d is not None)

    if estimate is None:
        return result(None, None, None, UNDEFINED,
                      "the sample has no positive stratum contribution, so the positive-part share is undefined")
    if len(valid) < 2:
        return result(estimate, None, None, UNDEFINED,
                      f"only {len(valid)} of {resamples} resamples had a positive total: no interval can be computed",
                      valid=len(valid))
    if len(valid) / resamples < min_valid_fraction:
        return result(estimate, None, None, UNDEFINED,
                      f"only {len(valid)} of {resamples} resamples ({len(valid) / resamples:.0%}) had a positive total, "
                      f"below the pre-specified minimum {min_valid_fraction:.0%}: an interval would be conditional "
                      f"on a subsample too different from the one drawn",
                      valid=len(valid))
    lo = valid[int((1 - confidence) / 2 * (len(valid) - 1))]
    hi = valid[int((1 + confidence) / 2 * (len(valid) - 1))]
    return result(estimate, lo, hi, DEFINED, valid=len(valid))


def _validated_band(band: tuple[float, float]) -> tuple[float, float]:
    try:
        b_low, b_high = band
    except (TypeError, ValueError):
        raise ValueError("band must be a (low, high) pair") from None
    for name, value in (("band low", b_low), ("band high", b_high)):
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
            raise ValueError(f"{name} {value!r} is not a finite number")
    if not 0 <= b_low < b_high <= 1:
        raise ValueError("band must satisfy 0 <= low < high <= 1")
    return float(b_low), float(b_high)


def band_verdict(low, high: float | None = None, band: tuple[float, float] = (0.7, 0.9)) -> str:
    """Compare an interval for the top share with a pre-registered band.

    "consistent" when the whole interval lies inside the band, "outside" when
    it does not touch the band, "inconclusive" otherwise, and "undefined"
    when there is no interval to compare (a ``BootstrapTopShare`` that is not
    defined, or a missing endpoint). A reversed or non-finite interval, an
    endpoint outside [0, 1] and a malformed or reversed band raise
    ``ValueError``: they are coding errors, not results. The band (what counts
    as "about 80 %") must be fixed before the data is seen.
    """
    if isinstance(low, BootstrapTopShare):
        if not low.defined:
            return UNDEFINED
        return band_verdict(low.low, low.high, band)
    b_low, b_high = _validated_band(band)
    if low is None or high is None:
        return UNDEFINED
    for name, value in (("low", low), ("high", high)):
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
            raise ValueError(f"{name} endpoint {value!r} is not a finite number")
        if not 0 <= value <= 1:
            raise ValueError(f"{name} endpoint {value!r} is outside [0, 1]")
    if low > high:
        raise ValueError(f"reversed interval: low {low!r} > high {high!r}")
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

    if not stratum_means:
        raise ValueError("need at least one stratum")
    if not isinstance(clusters, int) or clusters < 1:
        raise ValueError("clusters must be a positive integer")
    if not isinstance(decisions_per_cluster, int) or decisions_per_cluster < 1:
        raise ValueError("decisions_per_cluster must be a positive integer")
    for name, value in (("sd", sd), ("cluster_sd", cluster_sd), *((f"mean {i}", m) for i, m in enumerate(stratum_means))):
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
            raise ValueError(f"{name} must be a finite number, got {value!r}")
    if sd < 0 or cluster_sd < 0:
        raise ValueError("sd and cluster_sd must be non-negative")

    rng = random.Random(seed)
    names = [f"S{i + 1}" for i in range(len(stratum_means))]
    out = []
    for c in range(clusters):
        shift = rng.gauss(0, cluster_sd)
        for _ in range(decisions_per_cluster):
            i = rng.randrange(len(names))
            out.append((c, names[i], stratum_means[i] + shift + rng.gauss(0, sd)))
    return out
