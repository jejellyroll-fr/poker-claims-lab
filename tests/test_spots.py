"""STAT-005 (and STAT-004): spot frequency, impact, priority and concentration."""

import pytest

from poker_claims_lab.spots import (
    Spot,
    aggregate,
    apparent_top_share_under_noise,
    concentration_curve,
    pool_sparse,
    rank,
    signed_parts,
    strata_for_share,
    top_share,
)

COMMON = Spot("common", 20, 0.1, recoverable_fraction=0.8, study_hours=2)
RARE = Spot("rare", 0.5, 8.0, recoverable_fraction=0.5, study_hours=10)


def test_frequency_and_impact_ranks_reverse():
    assert COMMON.impact_bb100 == pytest.approx(2.0) and RARE.impact_bb100 == pytest.approx(4.0)
    assert rank([COMMON, RARE], lambda s: s.frequency_per_100) == ["common", "rare"]
    assert rank([COMMON, RARE], lambda s: s.impact_bb100) == ["rare", "common"]


def test_priority_depends_on_learning_assumptions():
    assert COMMON.priority == pytest.approx(0.8) and RARE.priority == pytest.approx(0.2)
    assert rank([COMMON, RARE], lambda s: s.priority) == ["common", "rare"]
    easy_rare = Spot("rare", 0.5, 8.0, recoverable_fraction=0.9, study_hours=2)
    assert rank([COMMON, easy_rare], lambda s: s.priority) == ["rare", "common"]


def test_zero_loss_has_no_concentration():
    assert concentration_curve([0.0, 0.0, 0.0]) is None
    assert top_share([0.0, 0.0], 0.2) is None and strata_for_share([0.0], 0.8) is None
    assert Spot("never wrong", 30, 0.0).impact_bb100 == 0


def test_equal_strata_are_not_concentrated():
    assert top_share([1.0] * 10, 0.2) == pytest.approx(0.2)
    assert top_share([1.0] * 7, 0.2) == pytest.approx(0.2)  # interpolates 1.4 strata
    assert strata_for_share([1.0] * 10, 0.8) == pytest.approx(0.8)


def test_concentrated_strata():
    values = [80.0, 5.0, 5.0, 5.0, 5.0]
    assert top_share(values, 0.2) == pytest.approx(0.8)
    assert strata_for_share(values, 0.8) == pytest.approx(0.2)
    assert concentration_curve(values)[0] == (0.0, 0.0) and concentration_curve(values)[-1] == (1.0, 1.0)


def test_signed_values_are_rejected_and_split():
    with pytest.raises(ValueError):
        concentration_curve([3.0, -1.0])
    parts = signed_parts([3.0, -1.0, 2.0, 0.0])
    assert parts["net"] == 4.0 and parts["positive_total"] == 5.0 and parts["negative_total"] == 1.0


def test_aggregation_is_a_partition():
    obs = [("d1", 0.2), ("d2", 0.5), ("d3", 0.1)]
    totals = aggregate(obs, lambda d: "flop" if d != "d3" else "river")
    assert totals == {"flop": pytest.approx(0.7), "river": pytest.approx(0.1)}
    assert sum(totals.values()) == pytest.approx(sum(v for _, v in obs))  # nothing counted twice
    with pytest.raises(ValueError):
        aggregate(obs + [("d1", 0.2)], lambda d: "flop")  # same decision twice
    with pytest.raises(ValueError):
        aggregate(obs, lambda d: ["flop", "turn"])  # two strata for one decision


def test_pool_sparse_keeps_totals():
    spots = [Spot("a", 10, 0.1, observations=5000), Spot("b", 0.2, 3.0, observations=40), Spot("c", 0.3, 1.0, observations=60)]
    pooled = pool_sparse(spots, min_observations=100)
    assert [s.name for s in pooled] == ["a", "other"]
    assert sum(s.impact_bb100 for s in pooled) == pytest.approx(sum(s.impact_bb100 for s in spots))
    assert sum(s.frequency_per_100 for s in pooled) == pytest.approx(sum(s.frequency_per_100 for s in spots))
    assert pool_sparse(spots, min_observations=10) == spots


def test_noise_inflates_concentration():
    # Numbers quoted in claims/STAT-005.md.
    assert round(apparent_top_share_under_noise(n=10), 2) == 0.43
    assert round(apparent_top_share_under_noise(n=100), 2) == 0.28
    assert round(apparent_top_share_under_noise(n=10_000), 2) == 0.21


def test_example_numbers():
    # The 10 synthetic strata of examples/stat005_spot_priority.py.
    impacts = [12 * 0.05, 10 * 0.08, 9 * 0.02, 3 * 0.30, 2 * 0.60, 4 * 0.15, 0.6 * 1.5, 5 * 0.04, 1 * 0.40, 0.4 * 2.0]
    assert sum(impacts) == pytest.approx(6.58)
    assert round(top_share(impacts, 0.2), 2) == 0.32
    assert round(strata_for_share(impacts, 0.8), 2) == 0.61
    assert round((12 * 0.05 + 10 * 0.08) / 6.58, 2) == 0.21
    curve = [round(y, 2) for _, y in concentration_curve(impacts)]
    assert curve == [0.0, 0.18, 0.32, 0.46, 0.58, 0.7, 0.79, 0.88, 0.94, 0.97, 1.0]  # the sheet's chart
    pairs = [impacts[i] + impacts[i + 1] for i in range(0, 10, 2)]
    assert round(top_share(pairs, 0.2), 2) == 0.27


@pytest.mark.parametrize("call", [
    lambda: Spot("x", -1, 0.1), lambda: Spot("x", 1, 0.1, recoverable_fraction=1.5), lambda: Spot("x", 1, 0.1, study_hours=0),
    lambda: top_share([1.0], 0), lambda: concentration_curve([]), lambda: strata_for_share([1.0], 1.5),
])
def test_invalid_inputs(call):
    with pytest.raises(ValueError):
        call()


# --- STAT-004: signed EV contributions ----------------------------------------

from poker_claims_lab.spots import band_verdict, cluster_bootstrap_top_share, signed_report, toy_records  # noqa: E402


def test_signed_report_synthetic_cases():
    equal = signed_report([1.0] * 10)
    assert equal["top_share_positive"] == pytest.approx(0.2) and equal["top_share_negative"] is None
    concentrated = signed_report([40, 40] + [2.5] * 8)
    assert concentrated["top_share_positive"] == pytest.approx(0.8)
    signed = signed_report([5, 3, 2, 0, 0, 0, 0, 0, -1, -4])
    assert (signed["net"], signed["positive_total"], signed["negative_total"]) == (5, 10, 5)
    assert signed["top_share_positive"] == pytest.approx(0.8) and signed["top_share_negative"] == pytest.approx(1.0)
    assert signed["naive_signed_top_share"] == pytest.approx(1.6)  # over 100 %: why it is not used
    zero = signed_report([3, 2, 0, 0, 0, 0, 0, 0, -2, -3])
    assert zero["net"] == 0 and zero["naive_signed_top_share"] is None  # zero denominator
    assert zero["top_share_positive"] == pytest.approx(1.0)


@pytest.mark.parametrize("low, high, verdict", [
    (0.72, 0.88, "consistent"), (0.70, 0.90, "consistent"), (0.53, 0.73, "inconclusive"),
    (0.40, 0.69, "outside"), (0.91, 0.99, "outside"), (0.60, 0.95, "inconclusive"),
])
def test_band_verdict(low, high, verdict):
    assert band_verdict(low, high, (0.70, 0.90)) == verdict


def test_cluster_bootstrap_is_reproducible_and_matches_the_sheet():
    records = toy_records([0.4, 0.3] + [0.05] * 8, clusters=1000, seed=1)
    res = cluster_bootstrap_top_share(records, resamples=500, seed=1)
    assert res.defined and res.invalid_resamples == 0 and res.clusters == 1000 and res.strata == 10
    assert res == cluster_bootstrap_top_share(records, resamples=500, seed=1)
    assert [round(x, 2) for x in (res.estimate, res.low, res.high)] == [0.62, 0.53, 0.73]
    assert res.low <= 0.7 / 1.1 <= res.high  # the true share is inside this draw's interval
    assert band_verdict(res, (0.70, 0.90)) == "inconclusive"
    coarse = [(c, f"P{(int(s[1:]) - 1) % 5 + 1}", v) for c, s, v in records]
    assert round(cluster_bootstrap_top_share(coarse, resamples=500, seed=1).estimate, 2) == 0.42


def test_bootstrap_unpacks_as_the_old_three_tuple():
    """Signature change: a BootstrapTopShare, still unpackable as (estimate, low, high)."""
    res = cluster_bootstrap_top_share(toy_records([0.4, 0.3] + [0.05] * 8, clusters=200, seed=3), resamples=100, seed=3)
    est, lo, hi = res
    assert (est, lo, hi) == res.as_tuple() == (res.estimate, res.low, res.high)
    assert None not in (est, lo, hi) and res.valid_fraction == 1.0


# --- Regression tests for the defect of issue #21 ----------------------------


def test_all_negative_sample_is_undefined_not_an_index_error():
    """The reproducible defect: every resample undefined used to raise IndexError."""
    res = cluster_bootstrap_top_share([(1, "A", -1.0), (2, "A", -2.0)], resamples=50, seed=0)
    assert res.status == "undefined" and res.estimate is None and res.interval is None
    assert res.valid_resamples == 0 and "stratum" in res.reason
    assert band_verdict(res) == "undefined"


def test_all_negative_with_two_strata_is_undefined():
    res = cluster_bootstrap_top_share([(1, "A", -1.0), (2, "B", -2.0)], resamples=50, seed=0)
    assert res.status == "undefined" and res.valid_resamples == 0
    assert "no positive stratum contribution" in res.reason
    assert band_verdict(res) == "undefined"


def test_all_zero_sample_is_undefined():
    res = cluster_bootstrap_top_share([(1, "A", 0.0), (2, "B", 0.0)], resamples=50, seed=0)
    assert res.status == "undefined" and res.estimate is None and res.reason


def test_mostly_undefined_resamples_refuse_an_interval():
    # Only cluster 1 carries positive mass: (2/3)^3 = 29.6 % of resamples are undefined.
    records = [(1, "A", 10.0), (2, "A", -1.0), (3, "B", -1.0)]
    res = cluster_bootstrap_top_share(records, resamples=400, seed=2)
    assert res.status == "undefined" and res.interval is None
    assert 0 < res.valid_resamples < res.resamples and res.valid_fraction < 0.9
    assert "below the pre-specified minimum" in res.reason
    # The estimate on the original sample is still reported, so the sample is not thrown away.
    # Two strata, so the top 20 % is 0.4 of the (single) positive stratum.
    assert res.estimate == pytest.approx(0.4)
    # Pre-specifying a lower threshold makes the same data report a conditional interval.
    loose = cluster_bootstrap_top_share(records, resamples=400, seed=2, min_valid_fraction=0.5)
    assert loose.defined and loose.invalid_resamples > 0
    assert "conditional" in loose.conditioning and band_verdict(loose) == "outside"


def test_some_undefined_resamples_are_counted_and_reported():
    # 3 of 8 clusters carry positive mass: ~2 % of resamples are undefined.
    records = [(c, f"S{c}", 5.0) for c in range(3)] + [(c, f"S{c}", -0.2) for c in range(3, 8)]
    res = cluster_bootstrap_top_share(records, resamples=400, seed=7, min_valid_fraction=0.9)
    assert res.defined and 0 < res.invalid_resamples < res.resamples
    assert res.valid_resamples + res.invalid_resamples == res.resamples
    assert "conditional" in res.conditioning


@pytest.mark.parametrize("records", [
    [(1, "A", float("nan")), (2, "B", 1.0)],
    [(1, "A", float("inf")), (2, "B", 1.0)],
    [(1, "", 1.0), (2, "B", 1.0)],
    [(1, "A"), (2, "B", 1.0)],
    [],
])
def test_cluster_bootstrap_rejects_non_finite_and_malformed_records(records):
    with pytest.raises(ValueError):
        cluster_bootstrap_top_share(records, resamples=50)


@pytest.mark.parametrize("kwargs", [
    {"confidence": 0.0}, {"confidence": 1.0}, {"confidence": float("nan")},
    {"strata_fraction": 0.0}, {"strata_fraction": 1.5},
    {"min_valid_fraction": 0.0}, {"min_valid_fraction": float("inf")},
    {"resamples": 5}, {"resamples": 100.0},
])
def test_cluster_bootstrap_rejects_bad_parameters(kwargs):
    records = toy_records([0.4, 0.3, 0.2], clusters=20, decisions_per_cluster=5, seed=0)
    with pytest.raises(ValueError):
        cluster_bootstrap_top_share(records, **kwargs)


def test_cluster_bootstrap_requires_two_clusters():
    with pytest.raises(ValueError):
        cluster_bootstrap_top_share([(1, "A", 1.0), (1, "B", 1.0)], resamples=50)
    with pytest.raises(ValueError):
        cluster_bootstrap_top_share([(1, "A", 1.0)], resamples=50)


def test_band_verdict_handles_missing_endpoints_and_validates_them():
    assert band_verdict(None, None) == "undefined"
    assert band_verdict(0.5, None) == "undefined"
    for call in (lambda: band_verdict(float("nan"), 0.8), lambda: band_verdict(0.5, float("inf")),
                 lambda: band_verdict(0.5, 0.4), lambda: band_verdict(-0.1, 0.8),
                 lambda: band_verdict(0.5, 1.2), lambda: band_verdict(0.5, 0.8, (0.9, 0.7)),
                 lambda: band_verdict(0.5, 0.8, (0.7, 1.5)), lambda: band_verdict(0.5, 0.8, (0.7,))):
        with pytest.raises(ValueError):
            call()


def test_non_finite_contributions_are_rejected_everywhere():
    with pytest.raises(ValueError):
        signed_report([1.0, float("nan")])
    with pytest.raises(ValueError):
        signed_parts([1.0, float("inf")])
    with pytest.raises(ValueError):
        aggregate([("d", float("nan"))], lambda d: "A")
    for bad in (float("nan"), float("inf")):
        with pytest.raises(ValueError):
            Spot("x", bad, 0.1)
        with pytest.raises(ValueError):
            Spot("x", 1.0, bad)
        with pytest.raises(ValueError):
            Spot("x", 1.0, 0.1, study_hours=bad)
        with pytest.raises(ValueError):
            apparent_top_share_under_noise(sd=bad)


# --- Seeded interval coverage -------------------------------------------------


def _coverage(means, clusters, decisions, cluster_sd=0.0, seeds=40, resamples=150):
    """Share of seeds whose 90 % interval contains the true positive-part share."""
    truth = top_share(means, 0.2)  # every mean is positive: the estimand is unambiguous
    hits = undefined = 0
    for seed in range(seeds):
        records = toy_records(means, clusters=clusters, decisions_per_cluster=decisions,
                              sd=1.0, cluster_sd=cluster_sd, seed=seed)
        res = cluster_bootstrap_top_share(records, resamples=resamples, seed=seed)
        if not res.defined:
            undefined += 1
            continue
        hits += res.low <= truth <= res.high
    return hits / seeds, undefined / seeds, truth


def test_interval_covers_the_truth_on_well_estimated_strata():
    coverage, undefined, truth = _coverage([4.0, 3.0] + [1.0] * 8, clusters=100, decisions=10)
    assert truth == pytest.approx(0.4667, abs=1e-3)
    assert undefined == 0
    assert 0.75 <= coverage <= 1.0  # nominal 90 %, deterministic under the seeds


def test_interval_coverage_with_cluster_correlation():
    coverage, undefined, _ = _coverage([4.0, 3.0] + [1.0] * 8, clusters=100, decisions=10, cluster_sd=1.0)
    assert undefined == 0
    assert 0.70 <= coverage <= 1.0  # correlation widens the interval; coverage stays high


def test_sparse_strata_bias_the_estimate_upward_and_the_bootstrap_does_not_correct_it():
    """Documented limitation, not a success: with few decisions per stratum, clamping
    negative stratum totals at zero inflates the apparent share, and the interval
    follows the biased estimate instead of covering the population value.

    This is why the sheet and the pre-registration require pooling sparse strata
    (``pool_sparse``) with a pre-registered threshold before ranking them.
    """
    truth = top_share([1.0] * 10, 0.2)
    coverage, undefined, _ = _coverage([1.0] * 10, clusters=12, decisions=6)
    assert undefined == 0  # every resample has some positive mass: the bias is not signalled
    assert coverage <= 0.5  # the 90 % interval almost never contains the population share
    ests = [cluster_bootstrap_top_share(toy_records([1.0] * 10, clusters=12, decisions_per_cluster=6, seed=s),
                                        resamples=100, seed=s).estimate for s in range(20)]
    assert sum(ests) / len(ests) > truth + 0.1  # upward bias, not sampling noise


def test_pooling_sparse_strata_is_what_removes_the_bias():
    """The remedy the sheets prescribe: pre-register a minimum and pool before ranking."""
    from poker_claims_lab.spots import pool_sparse

    strata = [Spot(f"S{i}", 1.0, 0.1, observations=60 if i < 2 else 5) for i in range(10)]
    pooled = pool_sparse(strata, min_observations=50)
    assert len(pooled) < len(strata) and sum(s.impact_bb100 for s in pooled) == pytest.approx(
        sum(s.impact_bb100 for s in strata))


def test_toy_records_reject_bad_parameters():
    with pytest.raises(ValueError):
        toy_records([1.0, 1.0], clusters=0)
    with pytest.raises(ValueError):
        toy_records([1.0, 1.0], decisions_per_cluster=0)
