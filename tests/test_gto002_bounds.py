"""GTO-002: exact versus approximate Nash, checked independently (issue #23).

The expected values below are derived by hand, not through the functions
under test:

* 2x2 game ``[[1, -1], [-1, 1]]``: value 0, equilibrium (1/2, 1/2).
  Profile ``p = (1/2 + d, 1/2 - d)`` gives ``u = 4d^2``, each player's
  best-response gain ``2d``, NashConv ``4d`` and floor ``-2d``.
* Kuhn poker: game value ``-1/18``; the CFR average strategy's NashConv and
  P1 floor are the numbers quoted in the sheet.
"""

from fractions import Fraction

import pytest

from poker_claims_lab import cfr, guarantees, kuhn

ITERS = (10, 100, 1000)
# (iterations, NashConv, P1 floor) quoted in GTO-002, to four decimals.
QUOTED = {10: (0.1823, -0.1181), 100: (0.0466, -0.0708), 1000: (0.0130, -0.0593)}


def independent_2x2(d):
    """Recompute the 2x2 profile with Fractions, straight from the matrix."""
    p = Fraction(1, 2) + Fraction(d)
    q = 1 - p
    m = [[Fraction(1), Fraction(-1)], [Fraction(-1), Fraction(1)]]
    u = p * p * m[0][0] + p * q * m[0][1] + q * p * m[1][0] + q * q * m[1][1]
    br1 = max(p * m[i][0] + q * m[i][1] for i in range(2))  # P1 picks a row
    br2 = max(-(p * m[0][j] + q * m[1][j]) for j in range(2))  # P2 picks a column
    return {"value": u, "br1": br1, "br2": br2}


@pytest.mark.parametrize("d", [1 / 100, 1 / 10, 1 / 1000])
def test_two_by_two_matches_hand_derivation(d):
    want = independent_2x2(d)
    got = guarantees.near_equilibrium(d)
    assert got.profile_value == pytest.approx(float(want["value"]))
    assert got.eps1 == pytest.approx(float(want["br1"]))
    assert got.eps2 == pytest.approx(float(want["br2"]))
    assert got.nash_conv == pytest.approx(float(4 * Fraction(d)))
    assert got.p1_floor == pytest.approx(float(-2 * Fraction(d)))
    assert got.p1_bound_from_nash_conv == pytest.approx(-float(4 * Fraction(d)))


@pytest.mark.parametrize("d", [1 / 100, 1 / 10])
def test_near_equilibrium_is_not_a_pair_of_best_responses(d):
    got = guarantees.near_equilibrium(d)
    assert not got.p1_best_response and not got.p2_best_response
    # The best response is pure: P1's row L earns 2d while the profile earns 4d^2.
    assert got.eps1 - got.profile_value == pytest.approx(2 * d - 4 * d * d)


def test_exact_equilibrium_has_zero_regret():
    got = guarantees.near_equilibrium(0.0)
    assert got.nash_conv == 0 and got.eps1 == 0 and got.eps2 == 0
    assert got.p1_best_response and got.p2_best_response


def test_kuhn_quoted_residuals_and_floors():
    solver = cfr.KuhnCFR()
    for target in ITERS:
        solver.run(target - solver.iterations)
        bounds = guarantees.security_bounds(*solver.average())
        nashconv, floor = QUOTED[target]
        assert bounds["nash_conv"] == pytest.approx(nashconv, abs=5e-5)
        assert bounds["p1_floor"] == pytest.approx(floor, abs=5e-5)


def test_each_floor_uses_the_opponents_regret():
    """The sharp bound is v - eps2, not v - eps1, and both are >= the NashConv bound."""
    for strategy in (kuhn.equilibrium(), cfr.KuhnCFR().run(200).average()):
        s1, s2 = strategy
        b = guarantees.security_bounds(s1, s2)
        assert b["nash_conv"] == pytest.approx(guarantees.nash_conv(s1, s2))
        assert b["p1_floor"] == pytest.approx(v_security(s1))
        assert b["p1_bound_from_nash_conv"] <= b["p1_floor"] + 1e-12
        assert b["p2_floor"] == pytest.approx(v_security2(s2))
        assert b["eps1"] >= 0 and b["eps2"] >= 0


def v_security(s1):
    """P1's security value, an independent expression: min over P2's pure replies."""
    return min(kuhn.value(s1, s2) for s2 in kuhn.pure_strategies(kuhn.P2_INFOSETS))


def v_security2(s2):
    return min(-kuhn.value(s1, s2) for s1 in kuhn.pure_strategies(kuhn.P1_INFOSETS))


def test_exact_equilibrium_is_a_pair_of_best_responses():
    s1, s2 = kuhn.equilibrium()
    assert kuhn.best_response_p1(s2)[0] == pytest.approx(kuhn.value(s1, s2))
    assert kuhn.best_response_p2(s1)[0] == pytest.approx(-kuhn.value(s1, s2))
    assert guarantees.nash_conv(s1, s2) == pytest.approx(0.0, abs=1e-12)


def test_multiplayer_equilibrium_payoff_is_not_a_security_value():
    """Three-player 'odd one out': equilibrium payoff 0, coalition security -1."""
    value, p_left = guarantees.security_vs_coalition(0)
    assert value == Fraction(-1)
    assert p_left == Fraction(1, 2)
    assert all(guarantees.mixed_payoffs([Fraction(1, 2)] * 3)[i] == 0 for i in range(3))
