"""HEUR-001: non-inferiority with a pre-registered margin and ceiling."""

import math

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
    equivalent,
    n_per_set_for_power,
    naive_not_significantly_worse,
    one_sided_z,
    power_non_inferiority,
    summarise,
    toy_scenarios,
)


def s(mean, se, n=1000):
    return Summary(mean, se, n, n)


MARGIN, CEILING = 0.05, 0.30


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


def test_equivalence_needs_both_sides():
    assert equivalent(s(0.10, 0.004), s(0.11, 0.004), MARGIN)
    assert not equivalent(s(0.10, 0.004), s(0.03, 0.004), MARGIN)  # much better on hold-out: not "equivalent"
    assert assess(s(0.10, 0.004), s(0.03, 0.004), MARGIN, CEILING).degradation_outcome == NON_INFERIOR


def test_summarise_plain_and_clustered():
    plain = summarise([1.0, 2.0, 3.0, 4.0])
    assert plain.mean == 2.5 and plain.se == pytest.approx(math.sqrt(1.6666666666666667 / 4))
    singletons = summarise([1.0, 2.0, 3.0, 4.0], ["a", "b", "c", "d"])
    assert singletons.se == pytest.approx(plain.se)  # one decision per cluster: same SE
    grouped = summarise([1.0, 1.0, 4.0, 4.0], ["a", "a", "b", "b"])
    assert grouped.clusters == 2 and grouped.se > summarise([1.0, 1.0, 4.0, 4.0]).se


def test_power_and_sample_size_agree():
    n = n_per_set_for_power(0.25, 0.05)
    assert n == 310
    assert power_non_inferiority(0.25, n, 0.05) >= 0.8 > power_non_inferiority(0.25, n - 10, 0.05)
    assert one_sided_z(0.05) == pytest.approx(1.6448536, abs=1e-6)


@pytest.mark.parametrize("call", [
    lambda: summarise([1.0]),
    lambda: summarise([1.0, float("nan")]),
    lambda: summarise([1.0, 2.0], ["a", "a"]),
    lambda: assess(s(0, 1), s(0, 1), 0, 1),
    lambda: assess(s(0, 1), s(0, 1), 1, 1, comparisons=0),
    lambda: n_per_set_for_power(0.25, 0.05, true_degradation=0.06),
])
def test_invalid_inputs(call):
    with pytest.raises(ValueError):
        call()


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
