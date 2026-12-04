import pytest

from poker_claims_lab import kuhn
from poker_claims_lab.cfr import KuhnCFR, exploitability_curve

ALPHAS = [0.0, 0.1, 1 / 6, 0.25, 1 / 3]


@pytest.mark.parametrize("alpha", ALPHAS)
def test_equilibrium_value_and_exploitability(alpha):
    s1, s2 = kuhn.equilibrium(alpha)
    assert kuhn.value(s1, s2) == pytest.approx(float(kuhn.GAME_VALUE))
    assert kuhn.exploitability(s1, s2) == pytest.approx(0.0, abs=1e-12)
    assert kuhn.p1_exploitability(s1) == pytest.approx(0.0, abs=1e-12)  # EXP-001


def test_alpha_out_of_range():
    with pytest.raises(ValueError):
        kuhn.equilibrium(0.5)


def test_gto_does_not_maximise_winnings():  # GTO-001
    eq1, _ = kuhn.equilibrium(0.0)
    passive = {(c, h): 0.0 for c, h in kuhn.P2_INFOSETS}
    passive[(kuhn.K, "b")] = passive[(kuhn.K, "c")] = 1.0
    assert kuhn.value(eq1, passive) == pytest.approx(-1 / 18)
    assert kuhn.best_response_p1(passive)[0] == pytest.approx(1 / 6)


def test_best_response_is_exploitable():  # GTO-001, COMPLEX-001
    always = kuhn.constant(kuhn.P2_INFOSETS, 1.0)
    br_value, br = kuhn.best_response_p1(always)
    assert br_value == pytest.approx(1 / 3)
    assert kuhn.value(kuhn.equilibrium(0)[0], always) == pytest.approx(1 / 9)
    assert kuhn.p1_exploitability(br) == pytest.approx(1 / 9)


def test_rounding_costs():  # GTO-003
    _, s2 = kuhn.equilibrium()
    rounded = {k: round(p) for k, p in s2.items()}
    assert kuhn.p2_exploitability(rounded) == pytest.approx(2 / 9)
    quarter = {k: round(p * 4) / 4 for k, p in s2.items()}
    assert kuhn.p2_exploitability(quarter) == pytest.approx(1 / 18)


def test_non_equilibrium_deviation_is_exploitable():  # EXP-001
    s1 = dict(kuhn.equilibrium(0)[0])
    s1[(kuhn.Q, "")] = 0.5
    assert kuhn.p1_exploitability(s1) == pytest.approx(1 / 18)


def test_strategy_validation():
    s1, s2 = kuhn.equilibrium()
    with pytest.raises(ValueError):
        kuhn.value({}, s2)
    with pytest.raises(ValueError):
        kuhn.value({**s1, (kuhn.J, ""): 1.5}, s2)


def test_cfr_converges():
    curve = dict(exploitability_curve([100, 2000]))
    assert curve[2000] < curve[100]
    assert curve[2000] < 0.01
    s1, s2 = KuhnCFR().run(2000).average()
    assert kuhn.value(s1, s2) == pytest.approx(-1 / 18, abs=2e-3)
    assert s2[(kuhn.Q, "b")] == pytest.approx(1 / 3, abs=0.02)
