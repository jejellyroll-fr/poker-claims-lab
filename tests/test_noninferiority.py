"""HEUR-001: non-inferiority with a pre-registered margin and ceiling.

Covers the three study designs (independent, clustered, paired), the
small-cluster t critical value, the minimum-information floor, input
validation, multiplicity, independent numerical cross-checks and seeded
type-I / coverage / power simulations (issue #22).
"""

import math
import random

import pytest

from poker_claims_lab.noninferiority import (
    ABOVE_CEILING,
    BELOW_CEILING,
    EXCEEDS_MARGIN,
    INCONCLUSIVE,
    NON_INFERIOR,
    TOY_ALPHA,
    TOY_CEILING,
    TOY_MARGIN,
    Summary,
    assess,
    assess_paired,
    equivalent,
    equivalent_paired,
    n_per_set_for_power,
    naive_not_significantly_worse,
    one_sided_t,
    one_sided_z,
    power_non_inferiority,
    student_t_sf,
    summarise,
    summarise_paired,
    t_critical,
    toy_paired_scenario,
    toy_scenarios,
)


def s(mean, se, n=1000, design="independent"):
    return Summary(mean, se, n, n, design)


MARGIN, CEILING = 0.05, 0.30


# --- The verdict rules (unchanged behaviour) -------------------------------


def test_precise_acceptable_loss_is_supported():
    a = assess(s(0.10, 0.004), s(0.11, 0.004), MARGIN, CEILING)
    assert a.degradation_outcome == NON_INFERIOR and a.ceiling_outcome == BELOW_CEILING
    assert a.supported and a.verdict == "supported within margin"


def test_significant_unacceptable_loss_exceeds_margin():
    a = assess(s(0.10, 0.004), s(0.25, 0.004), MARGIN, CEILING)
    assert a.degradation_outcome == EXCEEDS_MARGIN and a.verdict == "fails"


def test_underpowered_study_is_inconclusive_where_the_old_criterion_passes():
    dev, hold = s(0.10, 0.05, 30), s(0.18, 0.05, 30)
    assert naive_not_significantly_worse(dev, hold)  # the old rule would declare it generalises
    a = assess(dev, hold, MARGIN, CEILING)
    assert a.degradation_outcome == INCONCLUSIVE and not a.supported and a.verdict == "inconclusive"


def test_bound_equal_to_the_margin_is_not_enough():
    dev, hold = s(0.10, 0.01), s(0.12, 0.01)
    upper = assess(dev, hold, MARGIN, CEILING).upper
    a = assess(dev, hold, upper, CEILING)  # margin exactly at the upper bound
    assert a.upper == a.margin and a.degradation_outcome == INCONCLUSIVE and not a.supported
    assert assess(dev, hold, math.nextafter(upper, 1), CEILING).degradation_outcome == NON_INFERIOR


def test_low_degradation_with_high_absolute_loss_fails():
    a = assess(s(0.60, 0.004), s(0.60, 0.004), MARGIN, CEILING)
    assert a.degradation_outcome == NON_INFERIOR
    assert a.ceiling_outcome == ABOVE_CEILING and not a.supported and a.verdict == "fails"


def test_ceiling_can_be_inconclusive():
    a = assess(s(0.29, 0.02), s(0.30, 0.02), 0.2, CEILING)
    assert a.ceiling_outcome == INCONCLUSIVE and a.verdict == "inconclusive"


def test_multiple_comparisons_widen_the_bound():
    dev, hold = s(0.10, 0.01), s(0.11, 0.01)
    one, five = assess(dev, hold, MARGIN, CEILING), assess(dev, hold, MARGIN, CEILING, comparisons=5)
    assert five.alpha == pytest.approx(0.01) and five.upper > one.upper
    assert five.critical == pytest.approx(t_critical(999, 0.01))
    assert five.critical > one.critical  # the Bonferroni level needs a larger critical value


def test_equivalence_needs_both_sides():
    assert equivalent(s(0.10, 0.004), s(0.11, 0.004), MARGIN)
    assert not equivalent(s(0.10, 0.004), s(0.03, 0.004), MARGIN)  # much better on hold-out: not "equivalent"
    assert assess(s(0.10, 0.004), s(0.03, 0.004), MARGIN, CEILING).degradation_outcome == NON_INFERIOR


# --- Student-t critical value, standard library only ------------------------


@pytest.mark.parametrize(
    "df, alpha, expected",
    [
        (1, 0.05, 6.313752),
        (2, 0.05, 2.919986),
        (5, 0.05, 2.015048),
        (10, 0.05, 1.812461),
        (20, 0.05, 1.724718),
        (30, 0.05, 1.697261),
        (60, 0.05, 1.670649),
        (120, 0.05, 1.657651),
        (10, 0.025, 2.228139),
        (1, 0.10, 3.077684),
    ],
)
def test_t_critical_matches_published_values(df, alpha, expected):
    assert t_critical(df, alpha) == pytest.approx(expected, abs=1e-4)


def test_student_t_survival_function_is_consistent():
    assert student_t_sf(0.0, 7) == pytest.approx(0.5)
    assert student_t_sf(2.0, 9) == pytest.approx(1 - student_t_sf(-2.0, 9))
    assert student_t_sf(1e6, 5) < 1e-6
    for df in (1, 3, 12, 39, 200):
        for alpha in (0.005, 0.05, 0.2):
            assert student_t_sf(t_critical(df, alpha), df) == pytest.approx(alpha, abs=1e-9)
    assert one_sided_t(10, 0.05) == t_critical(10, 0.05)


def test_t_critical_rejects_invalid_arguments():
    for call in (lambda: t_critical(0, 0.05), lambda: t_critical(5, 0.0), lambda: t_critical(5, 0.5)):
        with pytest.raises(ValueError):
            call()


# --- Designs: independent, clustered, paired --------------------------------


def test_summarise_plain_and_clustered():
    plain = summarise([1.0, 2.0, 3.0, 4.0])
    assert plain.mean == 2.5 and plain.se == pytest.approx(math.sqrt(1.6666666666666667 / 4))
    assert plain.design == "independent"
    singletons = summarise([1.0, 2.0, 3.0, 4.0], ["a", "b", "c", "d"])
    assert singletons.se == pytest.approx(plain.se)  # one decision per cluster: same SE
    assert singletons.design == "clustered"
    grouped = summarise([1.0, 1.0, 4.0, 4.0], ["a", "a", "b", "b"])
    assert grouped.clusters == 2 and grouped.se > summarise([1.0, 1.0, 4.0, 4.0]).se


def test_cluster_robust_se_matches_an_independent_brute_force_formula():
    values = [0.4, -0.2, 1.1, 0.3, -0.5, 0.9, 0.0]
    labels = ["a", "a", "b", "b", "c", "c", "d"]
    n = len(values)
    mean = sum(values) / n
    totals = {}
    for v, g in zip(values, labels):
        totals[g] = totals.get(g, 0.0) + (v - mean)
    g = len(totals)
    variance = sum(t * t for t in totals.values()) / (n * n) * g / (g - 1)
    assert summarise(values, labels).se == pytest.approx(math.sqrt(variance), rel=1e-12)
    assert summarise(values, labels).df == g - 1


def test_paired_summary_has_known_analytical_answers():
    same = summarise_paired([0.2, 0.3, 0.4], [0.7, 0.8, 0.9])
    assert same.design == "paired" and same.clusters == 3 and same.n == 3
    assert same.mean == pytest.approx(0.5) and same.se == pytest.approx(0.0, abs=1e-15)
    differences = [1.0, 2.0, 3.0, 4.0]
    paired = summarise_paired([0.0, 0.0, 0.0, 0.0], differences)
    assert paired.mean == pytest.approx(2.5)
    assert paired.se == pytest.approx(math.sqrt(5 / 3) / 2)  # sd(diffs) / sqrt(4)


def test_paired_design_removes_the_shared_board_shift():
    paired, holdout, development = toy_paired_scenario()
    independent_combination = math.hypot(development.se, holdout.se)
    assert paired.se < independent_combination / 3  # pairing absorbs the board effect
    a = assess_paired(paired, holdout, TOY_MARGIN, TOY_CEILING, TOY_ALPHA)
    assert a.design == "paired" and a.df == min(paired.df, holdout.df)
    assert a.verdict in {"supported within margin", "inconclusive", "fails"}


def test_paired_data_cannot_take_the_independent_path():
    paired = summarise_paired([0.1, 0.2, 0.3], [0.2, 0.3, 0.4])
    holdout = summarise([0.2, 0.3, 0.4])
    with pytest.raises(ValueError, match="assess_paired"):
        assess(paired, holdout, MARGIN, CEILING)
    with pytest.raises(ValueError, match="equivalent_paired"):
        equivalent(paired, holdout, MARGIN)
    with pytest.raises(ValueError):
        assess_paired(holdout, holdout, MARGIN, CEILING)  # not a paired summary
    assert equivalent_paired(summarise_paired([0.1, 0.2, 0.3, 0.1], [0.11, 0.21, 0.29, 0.09]), MARGIN)


def test_paired_inputs_must_be_matched():
    with pytest.raises(ValueError):
        summarise_paired([0.1, 0.2, 0.3], [0.1, 0.2])
    with pytest.raises(ValueError):
        summarise_paired([0.1], [0.2])
    with pytest.raises(ValueError):
        summarise_paired([0.1, 0.2, 0.3], [0.1, 0.2, 0.3], pairs=["a", "b"])


def test_design_is_validated():
    with pytest.raises(ValueError):
        summarise([1.0, 2.0], design="paired")  # paired data has its own entry point
    with pytest.raises(ValueError):
        summarise([1.0, 2.0], design="hierarchical")


def test_degrees_of_freedom_come_from_the_smaller_cluster_count():
    development = Summary(0.10, 0.01, 1000, 40, "clustered")
    holdout = Summary(0.11, 0.01, 4000, 4000, "independent")
    a = assess(development, holdout, MARGIN, CEILING)
    assert a.df == 39 and a.critical == pytest.approx(t_critical(39, 0.05))
    assert a.critical > one_sided_z(0.05)  # the t bound is wider than the normal one


# --- Minimum information ----------------------------------------------------


def test_too_few_clusters_can_never_be_supported():
    six = Summary(0.10, 0.0005, 60, 6, "clustered")
    holdout = Summary(0.101, 0.0005, 60, 6, "clustered")
    a = assess(six, holdout, MARGIN, CEILING)
    assert a.information.startswith("insufficient") and not a.supported
    assert a.degradation_outcome == INCONCLUSIVE  # a tiny bound is not enough below the floor
    pre_registered = assess(six, holdout, MARGIN, CEILING, min_clusters=6)
    assert pre_registered.degradation_outcome == NON_INFERIOR and pre_registered.information == "ok"


def test_too_few_decisions_can_never_be_supported():
    a = assess(Summary(0.10, 0.0005, 20, 20), Summary(0.101, 0.0005, 20, 20), MARGIN, CEILING)
    assert a.information.startswith("insufficient") and a.degradation_outcome == INCONCLUSIVE


def test_insufficient_information_still_reports_a_clear_failure():
    a = assess(Summary(0.10, 0.001, 20, 20), Summary(0.60, 0.001, 20, 20), MARGIN, CEILING)
    assert a.information.startswith("insufficient")
    assert a.ceiling_outcome == ABOVE_CEILING and a.verdict == "fails"


@pytest.mark.parametrize(
    "call",
    [
        lambda: summarise([1.0]),
        lambda: summarise([1.0, float("nan")]),
        lambda: summarise([1.0, float("inf")]),
        lambda: summarise([1.0, 2.0], ["a", "a"]),
        lambda: summarise([1.0, 2.0], ["a"]),
        lambda: assess(s(0, 1), s(0, 1), 0, 1),
        lambda: assess(s(0, 1), s(0, 1), float("nan"), 1),
        lambda: assess(s(0, 1), s(0, 1), 1, 0),
        lambda: assess(s(0, 1), s(0, 1), 1, 1, comparisons=0),
        lambda: assess(s(0, 1), s(0, 1), 1, 1, alpha=0.5),
        lambda: assess(Summary(0, float("nan"), 30, 30), s(0, 1), 1, 1),
        lambda: assess(Summary(0, -1.0, 30, 30), s(0, 1), 1, 1),
        lambda: assess(Summary(0, 1, 30, 1), s(0, 1), 1, 1),
        lambda: n_per_set_for_power(0.25, 0.05, true_degradation=0.06),
        lambda: n_per_set_for_power(0.25, 0.05, design_effect=0.5),
        lambda: power_non_inferiority(0.25, 100, 0.05, design_effect=0.5),
    ],
)
def test_invalid_inputs(call):
    with pytest.raises(ValueError):
        call()


def test_invalid_inputs_cannot_produce_a_supported_verdict():
    """Whatever raises is fine; silently supporting is not."""
    for call in (
        lambda: assess(Summary(0, -1.0, 30, 30), s(0, 1), 1, 1),
        lambda: assess(s(0, 1), Summary(0, float("nan"), 30, 30), 1, 1),
    ):
        try:
            result = call()
        except ValueError:
            continue
        assert not result.supported


# --- Power planning with a design effect ------------------------------------


def test_power_and_sample_size_agree():
    n = n_per_set_for_power(0.25, 0.05)
    assert n == 310
    assert power_non_inferiority(0.25, n, 0.05) >= 0.8 > power_non_inferiority(0.25, n - 10, 0.05)
    assert one_sided_z(0.05) == pytest.approx(1.6448536, abs=1e-6)


def test_power_planning_accounts_for_clustering():
    base = n_per_set_for_power(0.25, 0.05)
    inflated = n_per_set_for_power(0.25, 0.05, design_effect=2.0)
    assert inflated >= 2 * base - 1
    assert power_non_inferiority(0.25, inflated, 0.05, design_effect=2.0) >= 0.8
    assert power_non_inferiority(0.25, base, 0.05, design_effect=2.0) < 0.8


# --- Seeded simulations: size, coverage, power ------------------------------


def _cluster_sample(rng, clusters, per_cluster, mean, noise_sd=1.0, cluster_sd=0.0):
    values, labels = [], []
    for g in range(clusters):
        shift = rng.gauss(0.0, cluster_sd) if cluster_sd else 0.0
        for _ in range(per_cluster):
            values.append(rng.gauss(mean + shift, noise_sd))
            labels.append(g)
    return values, labels


def _run(rng, clusters, per_cluster, dev_mean, hold_mean, reps, margin, **kwargs):
    """Outcomes of ``reps`` simulated studies at the given true degradation."""
    out = []
    for _ in range(reps):
        dev_v, dev_g = _cluster_sample(rng, clusters, per_cluster, dev_mean)
        hold_v, hold_g = _cluster_sample(rng, clusters, per_cluster, hold_mean)
        out.append(assess(summarise(dev_v, dev_g), summarise(hold_v, hold_g), margin, 100.0,
                          min_clusters=2, **kwargs))
    return out


@pytest.mark.parametrize("clusters, per_cluster, reps, tolerance", [(6, 20, 400, 0.10), (12, 20, 400, 0.09), (100, 10, 400, 0.08)])
def test_type_one_error_at_the_non_inferiority_boundary(clusters, per_cluster, reps, tolerance):
    """With the true degradation exactly at the margin, false support stays near alpha."""
    rng = random.Random(2022 + clusters)
    results = _run(rng, clusters, per_cluster, 0.0, 0.25, reps, margin=0.25)
    rate = sum(r.degradation_outcome == NON_INFERIOR for r in results) / reps
    assert rate <= tolerance
    assert rate >= 0.005  # the simulation does exercise the boundary, it is not trivially conservative
    assert all(r.df == clusters - 1 for r in results)


@pytest.mark.parametrize("clusters, per_cluster, floor", [(12, 20, 0.86), (100, 10, 0.90)])
def test_interval_coverage_of_the_true_degradation(clusters, per_cluster, floor):
    rng = random.Random(3033 + clusters)
    results = _run(rng, clusters, per_cluster, 0.0, 0.10, reps=400, margin=0.50)
    covered = sum(lo <= 0.10 <= hi for lo, hi in (r.two_sided_interval for r in results)) / 400
    assert covered >= floor


def test_power_well_below_the_margin():
    rng = random.Random(4044)
    results = _run(rng, 100, 10, 0.0, 0.0, reps=400, margin=0.15)
    power = sum(r.degradation_outcome == NON_INFERIOR for r in results) / 400
    assert power >= 0.85


# The numbers quoted in claims/HEUR-001.md.
EXPECTED = {
    "1 well powered, small degradation": ("supported within margin", False),
    "2 underpowered": ("inconclusive", True),
    "3 clearly worse on new spots": ("fails", False),
    "4 equally bad on both sets": ("fails", True),
    "5a 40 boards, boards ignored": ("supported within margin", True),
    "5b 40 boards, board clusters": ("inconclusive", True),
}


def test_toy_scenarios_match_the_sheet():
    scenarios = toy_scenarios()
    assert list(scenarios) == list(EXPECTED)
    for name, (dev, hold) in scenarios.items():
        verdict, old = EXPECTED[name]
        assert assess(dev, hold, TOY_MARGIN, TOY_CEILING, TOY_ALPHA).verdict == verdict, name
        assert naive_not_significantly_worse(dev, hold, TOY_ALPHA) == old, name
    (d5a, h5a), (d5b, h5b) = scenarios["5a 40 boards, boards ignored"], scenarios["5b 40 boards, board clusters"]
    assert h5b.se > 5 * h5a.se  # 40 boards, not 4000 independent decisions
