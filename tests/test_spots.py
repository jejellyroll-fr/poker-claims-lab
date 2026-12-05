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
    est, lo, hi = cluster_bootstrap_top_share(records, resamples=500, seed=1)
    assert (est, lo, hi) == cluster_bootstrap_top_share(records, resamples=500, seed=1)
    assert [round(x, 2) for x in (est, lo, hi)] == [0.62, 0.53, 0.73]
    assert lo <= 0.7 / 1.1 <= hi  # the true share is inside this draw's interval
    assert band_verdict(lo, hi) == "inconclusive"
    coarse = [(c, f"P{(int(s[1:]) - 1) % 5 + 1}", v) for c, s, v in records]
    assert round(cluster_bootstrap_top_share(coarse, resamples=500, seed=1)[0], 2) == 0.42


def test_cluster_bootstrap_rejects_bad_input():
    with pytest.raises(ValueError):
        cluster_bootstrap_top_share([(1, "S1", 1.0)], resamples=50)
    with pytest.raises(ValueError):
        cluster_bootstrap_top_share([(1, "S1", 1.0), (2, "S1", 1.0)], resamples=5)
    with pytest.raises(ValueError):
        band_verdict(0.5, 0.4)
