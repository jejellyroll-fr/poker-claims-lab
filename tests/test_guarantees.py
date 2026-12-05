"""GTO-002: equilibrium guarantees and the conditions they need."""

from fractions import Fraction

import pytest

from poker_claims_lab import guarantees as g
from poker_claims_lab import kuhn
from poker_claims_lab.cfr import KuhnCFR

V = float(kuhn.GAME_VALUE)  # -1/18 for P1
ALPHAS = [0.0, 0.1, 1 / 6, 0.25, 1 / 3]


# 1. Two-player zero-sum ------------------------------------------------------


@pytest.mark.parametrize("alpha", ALPHAS)
def test_equilibrium_guarantees_the_game_value(alpha):
    s1, s2 = kuhn.equilibrium(alpha)
    assert g.security_p1(s1) == pytest.approx(V)
    assert g.security_p2(s2) == pytest.approx(-V)


@pytest.mark.parametrize("alpha", ALPHAS)
def test_equilibria_are_interchangeable_in_two_player_zero_sum(alpha):
    # any P1 equilibrium against P2's equilibrium yields the value
    s1, _ = kuhn.equilibrium(alpha)
    _, s2 = kuhn.equilibrium(0.0)
    assert kuhn.value(s1, s2) == pytest.approx(V)


def test_best_response_wins_more_but_guarantees_less():
    eq1, _ = kuhn.equilibrium(0.0)
    always = kuhn.constant(kuhn.P2_INFOSETS, 1.0)
    br_value, br = kuhn.best_response_p1(always)
    assert br_value == pytest.approx(1 / 3) and kuhn.value(eq1, always) == pytest.approx(1 / 9)
    assert g.security_p1(br) == pytest.approx(-1 / 6)  # 1/9 below the value
    assert g.security_p1(br) < g.security_p1(eq1)


def test_nash_conv_is_twice_the_average_exploitability():
    s1, s2 = KuhnCFR().run(50).average()
    assert g.nash_conv(s1, s2) == pytest.approx(2 * kuhn.exploitability(s1, s2))
    assert g.nash_conv(s1, s2) == pytest.approx(kuhn.p1_exploitability(s1) + kuhn.p2_exploitability(s2))


@pytest.mark.parametrize("iterations", [10, 100, 1000])
def test_approximate_equilibrium_keeps_a_bounded_guarantee(iterations):
    s1, s2 = KuhnCFR().run(iterations).average()
    bound = g.security_lower_bound_p1(s1, s2)
    assert g.security_p1(s1) >= bound - 1e-12
    assert g.security_p1(s1) <= V + 1e-12  # nobody guarantees more than the value


def test_cfr_guarantee_approaches_the_value():
    solver = KuhnCFR()
    gaps = []
    for n in (10, 100, 1000):
        solver.run(n - solver.iterations)
        s1, _ = solver.average()
        gaps.append(V - g.security_p1(s1))
    assert gaps[0] > gaps[1] > gaps[2] > 0
    assert gaps[2] == pytest.approx(0.0038, abs=1e-4)


# 2. Multiplayer ----------------------------------------------------------------


def test_odd_one_out_is_zero_sum():
    import itertools

    for profile in itertools.product("LR", repeat=3):
        assert sum(g.odd_one_out_payoffs(profile)) == 0


def test_odd_one_out_equilibria():
    assert g.pure_nash_equilibria() == [("L", "L", "L"), ("R", "R", "R")]
    assert g.odd_one_out_payoffs(("L", "L", "L")) == (0, 0, 0)
    # the uniform mix is also an equilibrium: every unilateral deviation is worth 0
    half = Fraction(1, 2)
    assert g.mixed_payoffs([half] * 3) == (0, 0, 0)
    for p in (Fraction(0), Fraction(1)):
        assert g.mixed_payoffs([p, half, half])[0] == 0


def test_joint_deviation_breaks_the_equilibrium_payoff():
    # neither B nor C gains alone, but together they push A from 0 to -2
    assert g.odd_one_out_payoffs(("L", "R", "L"))[1] == -2
    assert g.odd_one_out_payoffs(("L", "L", "R"))[2] == -2
    assert g.odd_one_out_payoffs(("L", "R", "R")) == (-2, 1, 1)


def test_equilibria_are_not_interchangeable_in_multiplayer():
    # A plays its part of LLL, B and C play their parts of RRR
    assert g.odd_one_out_payoffs(("L", "R", "R"))[0] == -2


def test_security_against_a_coalition_is_below_the_equilibrium_payoff():
    value, p = g.security_vs_coalition(0)
    assert (value, p) == (Fraction(-1), Fraction(1, 2))
    assert value < 0  # equilibrium payoff


def test_payoff_validation():
    with pytest.raises(ValueError):
        g.odd_one_out_payoffs(("L", "L"))
    with pytest.raises(ValueError):
        g.odd_one_out_payoffs(("L", "L", "X"))


# 3. Abstraction ----------------------------------------------------------------


def test_abstract_guarantee_is_not_a_full_game_guarantee():
    r = g.abstraction_report()
    assert r.abstract_guarantee == Fraction(5, 8)
    assert r.mapped_worst_case == Fraction(1, 2)
    assert r.full_game_value == Fraction(7, 12)
    assert r.overstatement == Fraction(1, 8)
    assert r.loss_vs_full_equilibrium == Fraction(1, 12)


def test_full_game_value_is_the_bettor_guarantee():
    # the bettor guarantees 5/12 by betting 2x pot with all nuts and
    # bluffing at the indifference ratio 2/5; the caller then gets 7/12
    # whatever it calls
    pot, q, b = Fraction(1), Fraction(1, 4), Fraction(2)
    bluffs = q * b / (pot + b)
    assert bluffs / (q + bluffs) == Fraction(2, 5)
    for c in (Fraction(0), Fraction(1, 3), Fraction(1)):
        bettor = q * (pot + c * b) + bluffs * ((1 - c) * pot - c * b)
        assert pot - bettor == Fraction(7, 12)


def test_an_extra_bet_size_lowers_the_caller_value():
    one = g.caller_value_vs_best_response(g.mdf_caller(g.ABSTRACT_SIZES))
    two = g.caller_value_vs_best_response(g.mdf_caller(g.FULL_SIZES))
    assert two < one


# 4. Node locking ---------------------------------------------------------------


def test_locked_response_depends_on_the_estimate():
    action, rows = g.node_lock_sensitivity(0.40, (0.20, 0.30, 1 / 3, 0.40, 0.50))
    assert action == "call"
    by_share = {round(r.true_bluff_share, 4): r for r in rows}
    assert by_share[0.2].locked == pytest.approx(-0.4)
    assert by_share[0.2].equilibrium == pytest.approx(-0.2)
    assert by_share[0.4].locked == pytest.approx(0.2) == by_share[0.4].best_response
    for r in rows:  # the locked call beats the MDF mix exactly when bluffs exceed 1/3
        if r.true_bluff_share > 1 / 3 + 1e-9:
            assert r.locked > r.equilibrium
        elif r.true_bluff_share < 1 / 3 - 1e-9:
            assert r.locked < r.equilibrium


def test_lock_at_indifference_is_rejected():
    with pytest.raises(ValueError):
        g.node_lock_sensitivity(1 / 3, (0.2,))
