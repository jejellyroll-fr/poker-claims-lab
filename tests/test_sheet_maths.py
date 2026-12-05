"""Closed forms and chart values quoted in the claim sheets' "maths" sections."""

import math
import random
from statistics import NormalDist

import pytest

from poker_claims_lab import icm, kuhn, stats
from poker_claims_lab.ev import Holding, ev_bet, ev_check

# EV-001 / EV-002: bet minus check = denial gain + called result -------------


def decomposition(pot, bet, villain):
    total = sum(h.weight for h in villain)
    gain = 0.0
    for h in villain:
        w = h.weight / total
        if h.calls:
            gain += w * (h.equity_if_called * (pot + 2 * bet) - bet - h.equity_if_checked * pot)
        else:
            gain += w * pot * (1 - h.equity_if_checked)
    return gain


def test_bet_minus_check_decomposition_random_ranges():
    rng = random.Random(2026)
    for _ in range(200):
        villain = []
        for _ in range(rng.randint(1, 5)):
            e = rng.random()
            villain.append(Holding(rng.random() + 0.01, equity_if_checked=e, equity_if_called=e, calls=rng.random() < 0.5))
        pot, bet = rng.uniform(1, 20), rng.uniform(1, 30)
        assert ev_bet(pot, bet, villain) - ev_check(pot, villain) == pytest.approx(decomposition(pot, bet, villain))


@pytest.mark.parametrize(
    "fold, call, e_call, bet, expected",
    [
        (0.6, 0.4, 0.15, 7.0, [-1.96, -1.36, -0.76, -0.16, 0.44, 1.04]),  # EV-002 spot A mix
        (0.8, 0.2, 0.15, 7.0, [-0.98, -0.18, 0.62, 1.42, 2.22, 3.02]),  # EV-002 spot B mix
    ],
)
def test_protection_chart(fold, call, e_call, bet, expected):
    for x, want in zip((0, 0.1, 0.2, 0.3, 0.4, 0.5), expected):
        villain = [Holding(call, e_call, e_call, True), Holding(fold, 1 - x, 1 - x, False)]
        assert ev_bet(10.0, bet, villain) - ev_check(10.0, villain) == pytest.approx(want)


# EXP-001: one bluff for three value bets keeps P2's queen indifferent -------


@pytest.mark.parametrize("alpha", [0.05, 0.1, 0.2, 1 / 3])
def test_queen_indifferent_for_every_alpha(alpha):
    s1, s2 = kuhn.equilibrium(alpha)
    calls, folds = dict(s2), dict(s2)
    calls[(kuhn.Q, "b")], folds[(kuhn.Q, "b")] = 1.0, 0.0
    assert kuhn.value(s1, calls) == pytest.approx(kuhn.value(s1, folds))


# GTO-003: cost of moving P2's queen call away from 1/3 ----------------------


@pytest.mark.parametrize("q", [0.0, 0.1, 0.2, 0.25, 0.3, 1 / 3, 0.35, 0.4, 0.5, 0.6, 0.8, 1.0])
def test_queen_call_cost_closed_form(q):
    _, s2 = kuhn.equilibrium()
    s2 = dict(s2)
    s2[(kuhn.Q, "b")] = q
    predicted = (1 / 3 - q) / 2 if q < 1 / 3 else (q - 1 / 3) / 6
    assert kuhn.p2_exploitability(s2) == pytest.approx(predicted, abs=1e-12)


# ICM-001: Harville worked example ---------------------------------------------


def test_harville_worked_example():
    s = [5000, 3000, 2000]
    first = 2000 / 10_000
    second = 0.5 * 2000 / 5000 + 0.3 * 2000 / 7000
    third = 1 - first - second
    assert second == pytest.approx(2 / 7)
    assert 50 * first + 30 * second + 20 * third == pytest.approx(icm.icm_equity(s, [50, 30, 20])[2])
    rp = icm.risk_premium(s, [50, 30, 20], hero=1, villain=0)
    assert (rp["equity_now"], rp["if_win"], rp["if_lose"]) == pytest.approx((32.75, 41.0, 20.0))
    assert rp["icm_break_even"] == pytest.approx(12.75 / 21)


# STAT-001: top-20 % share under zero skill, and persistence -------------------


def test_zero_skill_top_share_closed_form():
    z = NormalDist().inv_cdf(0.8)
    assert math.exp(-z * z / 2) == pytest.approx(0.7018, abs=1e-4)


def test_persistence_closed_form():
    skill_var = 0.1 * 0.9 * 5**2  # 10 % of players at +5 bb/100
    noise_var = 100**2 / (50_000 / 100)
    assert skill_var / (skill_var + noise_var) == pytest.approx(0.1011, abs=1e-4)


# STAT-002 / STAT-003: chart values ----------------------------------------------


@pytest.mark.parametrize(
    "hands, half_width",
    [(10_000, 19.6), (25_000, 12.4), (50_000, 8.77), (100_000, 6.2), (250_000, 3.92), (500_000, 2.77), (1_000_000, 1.96)],
)
def test_interval_half_width(hands, half_width):
    lo, hi = stats.winrate_interval(0.0, 100.0, hands)
    assert hi == pytest.approx(half_width, abs=0.01)


@pytest.mark.parametrize(
    "hands, low, high",
    [(100_000, -4198, 8198), (250_000, -4800, 14800), (500_000, -3859, 23859), (1_000_000, 400, 39600),
     (2_000_000, 12281, 67719), (4_000_000, 40800, 119200)],
)
def test_long_run_band(hands, low, high):
    ev = 2.0 * hands / 100
    sd = stats.sd_of_total(100.0, hands)
    assert round(ev - 1.96 * sd) == low and round(ev + 1.96 * sd) == high


# EV-002: where protection starts to pay -----------------------------------------


@pytest.mark.parametrize("fold, call, crossing", [(0.6, 0.4, 0.3267), (0.8, 0.2, 0.1225)])
def test_protection_break_even(fold, call, crossing):
    # f * P * x = c * B * (1 - 2 e_C), with P = 10, B = 7, e_C = 0.15
    assert call * 7 * 0.7 / (fold * 10) == pytest.approx(crossing, abs=1e-4)


# EQ-001: equities quoted in the sheet ---------------------------------------------


def test_quoted_equities():
    from poker_claims_lab.equity import equity, monte_carlo_stderr

    flop = equity([["Qs", "Jh"], ["8c", "8d"]], ["Ts", "9d", "2c"])
    assert [round(e, 3) for e in flop] == [0.435, 0.565]
    turn = equity([["As", "Kd"], ["7h", "7c"], ["Qs", "Qd"]], ["Js", "5d", "2c", "9h"])
    assert [round(e, 3) for e in turn] == [0.143, 0.048, 0.810]
    pre = equity([["Kc", "2d"], ["7s", "6s"]], samples=4000, seed=7)
    assert round(pre[0], 3) == 0.496
    assert 1.96 * monte_carlo_stderr(pre[0], 4000) == pytest.approx(0.0155, abs=5e-4)


@pytest.mark.parametrize("alpha", [0.0, 0.1, 0.2, 1 / 3])
def test_jack_bluff_after_check_indifferent_for_every_alpha(alpha):
    s1, s2 = kuhn.equilibrium(alpha)
    bluff, check = dict(s2), dict(s2)
    bluff[(kuhn.J, "c")], check[(kuhn.J, "c")] = 1.0, 0.0
    assert kuhn.value(s1, bluff) == pytest.approx(kuhn.value(s1, check))
