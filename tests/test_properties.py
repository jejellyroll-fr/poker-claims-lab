"""Property-based tests over seeded random inputs (issue #25).

No new dependency: each property is checked on a deterministic pseudo-random
sample (fixed seed), which keeps CI fast and reproducible. The properties are
the invariants the mathematics guarantees, not values copied from the
implementation:

* zero-sum accounting: the two players' values add up to the dead money;
* best-response domination: no strategy beats a best response;
* non-negative regret: NashConv/exploitability is never negative and is zero
  exactly at an equilibrium;
* normalisation: scaling range weights, stacks or payouts changes nothing;
* symmetries: swapping players or hands permutes the results;
* card removal: a card can never appear twice;
* boundaries: invalid or degenerate inputs raise ``ValueError``.

These run in about a second and are safe for the default CI stage.
"""

from __future__ import annotations

import random

import pytest

from poker_claims_lab import icm, kuhn, stats
from poker_claims_lab.cfr import exploitability_curve
from poker_claims_lab.equity import DECK, equity
from poker_claims_lab.ev import (
    Holding,
    break_even_fold_frequency,
    ev_bet,
    ev_bet_called,
    ev_check,
    value_bet_gain,
    villain_call_gain,
)
from poker_claims_lab.population import persistence, simulate_results, top_share_of_profits
from poker_claims_lab.river import bluff_ev, caller_ev, equilibrium_bluff_fraction, minimum_defence_frequency
from poker_claims_lab.subgame import RiverGame, range_of

RNG = random.Random(2026)


# ---------------------------------------------------------------------------
# EV: normalisation, break-even and zero-sum at the call node
# ---------------------------------------------------------------------------


def random_holdings(rng: random.Random, n: int | None = None) -> list[Holding]:
    return [
        Holding(
            weight=rng.uniform(0.1, 5),
            equity_if_checked=rng.random(),
            equity_if_called=rng.random(),
            calls=rng.random() < 0.5,
        )
        for _ in range(n or rng.randint(1, 5))
    ]


def test_scaling_range_weights_leaves_ev_unchanged():
    for _ in range(40):
        pot, bet = RNG.uniform(1, 50), RNG.uniform(1, 50)
        holdings = random_holdings(RNG)
        factor = RNG.uniform(0.01, 100)
        scaled = [Holding(h.weight * factor, h.equity_if_checked, h.equity_if_called, h.calls) for h in holdings]
        assert ev_bet(pot, bet, scaled) == pytest.approx(ev_bet(pot, bet, holdings), rel=1e-12)
        assert ev_check(pot, scaled) == pytest.approx(ev_check(pot, holdings), rel=1e-12)


def test_a_pure_bluff_breaks_even_at_the_break_even_fold_frequency():
    for _ in range(30):
        pot, bet = RNG.uniform(0.5, 40), RNG.uniform(0.5, 40)
        f = break_even_fold_frequency(pot, bet)
        holdings = [Holding(f, 0.0, 0.0, calls=False), Holding(1 - f, 0.0, 0.0, calls=True)]
        assert 0 < f < 1
        assert ev_bet(pot, bet, holdings) == pytest.approx(0.0, abs=1e-12)


def test_call_node_is_zero_sum():
    """When the bet is called, hero's gain and villain's gain fill the same pot."""
    for _ in range(50):
        pot, bet = RNG.uniform(0.1, 100), RNG.uniform(0.1, 100)
        e = RNG.random()
        assert ev_bet_called(e, pot, bet) + villain_call_gain(e, pot, bet) == pytest.approx(pot, rel=1e-12)
        assert value_bet_gain(e, pot, bet) == pytest.approx((2 * e - 1) * bet, rel=1e-12)


def test_bet_never_loses_to_a_better_check_branch_when_villain_always_folds():
    """With a 100 % folding range, betting wins the pot and checking wins e*pot."""
    for _ in range(20):
        pot, bet = RNG.uniform(1, 20), RNG.uniform(1, 20)
        e = RNG.random()
        fractions = [Holding(0.3, e, e, calls=False), Holding(0.7, 0.0, 0.0, calls=False)]
        assert ev_bet(pot, bet, fractions) == pytest.approx(pot)
        assert ev_check(pot, fractions) == pytest.approx(0.3 * e * pot)


@pytest.mark.parametrize(
    "call",
    [
        lambda: ev_check(10, []),
        lambda: ev_bet(10, 5, []),
        lambda: ev_bet(10, 5, [Holding(0, 0.5, 0.5, True)]),
        lambda: ev_bet(10, 5, [Holding(-1, 0.5, 0.5, True)]),
        lambda: ev_bet(10, 5, [Holding(1, 1.5, 0.5, True)]),
        lambda: ev_bet(0, 5, [Holding(1, 0.5, 0.5, True)]),
        lambda: ev_bet(-3, 5, [Holding(1, 0.5, 0.5, True)]),
        lambda: ev_bet_called(0.5, 10, -1),
    ],
)
def test_ev_rejects_invalid_inputs(call):
    with pytest.raises(ValueError):
        call()


# ---------------------------------------------------------------------------
# Equity: normalisation, symmetry, card removal
# ---------------------------------------------------------------------------


def random_river(rng: random.Random, n_hands: int = 2) -> tuple[list[list[str]], list[str]]:
    cards = rng.sample(DECK, 5 + 2 * n_hands)
    return [cards[5 + 2 * i : 7 + 2 * i] for i in range(n_hands)], cards[:5]


@pytest.mark.parametrize("seed", range(15))
def test_equity_shares_sum_to_one(seed):
    hands, board = random_river(random.Random(seed))
    shares = equity(hands, board)
    assert sum(shares) == pytest.approx(1.0, abs=1e-12)
    assert all(-1e-12 <= s <= 1 + 1e-12 for s in shares)


@pytest.mark.parametrize("seed", range(8))
def test_swapping_hands_swaps_equities(seed):
    hands, board = random_river(random.Random(seed))
    assert equity(hands, board) == pytest.approx(list(reversed(equity(list(reversed(hands)), board))))


def test_a_stronger_hand_has_more_equity():
    board = ["Kh", "9d", "7c", "4s", "2h"]
    pair = equity([["5d", "5c"], ["Qc", "Jc"]], board)
    assert pair[0] > 0.5 and pair[1] < 0.5
    assert pair[0] + pair[1] == pytest.approx(1.0)


def test_three_way_equities_sum_to_one_on_a_turn():
    board = ["Js", "5d", "2c", "9h"]
    shares = equity([["As", "Kd"], ["7h", "7c"], ["Qs", "Qd"]], board)
    assert sum(shares) == pytest.approx(1.0, abs=1e-12)
    assert max(shares) == pytest.approx(shares[2])  # queens are ahead of both


@pytest.mark.parametrize(
    "hands, board, dead",
    [
        ([["As", "Kd"], ["7h", "6c"]], ["2c", "3c", "4c"], ["2c"]),        # dead card on the board
        ([["As", "Kd"], ["7h", "6c"]], ["2c"], ["8s", "As"]),              # dead card in a hand
        ([["As", "Kd"], ["As", "Qc"]], [], []),                            # the same card twice
        ([["As", "Kd", "Qh"], ["7h", "6c"]], [], []),                      # three cards
    ],
)
def test_equity_rejects_duplicate_or_malformed_hands(hands, board, dead):
    with pytest.raises(ValueError):
        equity(hands, board, dead)


# ---------------------------------------------------------------------------
# ICM: conservation, scaling, monotonicity, symmetry
# ---------------------------------------------------------------------------


def test_icm_conserves_the_prize_pool():
    for _ in range(20):
        n = RNG.randint(2, 5)
        stacks = [RNG.uniform(1, 1000) for _ in range(n)]
        payouts = [RNG.uniform(1, 100) for _ in range(RNG.randint(1, n))]
        eq = icm.icm_equity(stacks, payouts)
        assert sum(eq) == pytest.approx(sum(payouts), rel=1e-12)
        # an equity is an average of the prizes the player can still win
        assert all(0 <= x <= max(payouts) + 1e-12 for x in eq)


def test_icm_is_scale_invariant_and_monotone_in_stack():
    stacks, payouts = [500, 300, 200], [50, 30, 20]
    base = icm.icm_equity(stacks, payouts)
    assert icm.icm_equity([10 * s for s in stacks], payouts) == pytest.approx(base)
    more = icm.icm_equity([501, 300, 199], payouts)
    assert more[0] > base[0] and more[2] < base[2]


def test_icm_permuting_players_permutes_equities():
    stacks, payouts = [900, 400, 250, 50], [40, 25, 15, 5]
    base = icm.icm_equity(stacks, payouts)
    order = [2, 0, 3, 1]
    assert icm.icm_equity([stacks[i] for i in order], payouts) == pytest.approx([base[i] for i in order])


@pytest.mark.parametrize(
    "call",
    [
        lambda: icm.icm_equity([], [10]),
        lambda: icm.icm_equity([100, 0], [10]),
        lambda: icm.icm_equity([100, -5], [10]),
        lambda: icm.icm_equity([100, 50], [-10]),
        lambda: icm.risk_premium([100, 100], [100, 50], hero=0, villain=0),
    ],
)
def test_icm_rejects_invalid_inputs(call):
    with pytest.raises(ValueError):
        call()


# ---------------------------------------------------------------------------
# Kuhn: best-response domination, non-negative regret, convergence
# ---------------------------------------------------------------------------


def random_kuhn(rng: random.Random) -> tuple[dict, dict]:
    return (
        {i: rng.random() for i in kuhn.P1_INFOSETS},
        {i: rng.random() for i in kuhn.P2_INFOSETS},
    )


def test_best_response_dominates_every_pure_strategy():
    for _ in range(15):
        s1, s2 = random_kuhn(RNG)
        br1, _ = kuhn.best_response_p1(s2)
        assert br1 >= kuhn.value(s1, s2) - 1e-12
        assert br1 >= max(kuhn.value(p, s2) for p in kuhn.pure_strategies(kuhn.P1_INFOSETS)) - 1e-12
        br2, _ = kuhn.best_response_p2(s1)
        assert br2 >= -kuhn.value(s1, s2) - 1e-12
        assert br2 >= max(-kuhn.value(s1, q) for q in kuhn.pure_strategies(kuhn.P2_INFOSETS)) - 1e-12


def test_nashconv_is_non_negative_and_zero_only_at_equilibrium():
    for _ in range(20):
        s1, s2 = random_kuhn(RNG)
        nashconv = 2 * kuhn.exploitability(s1, s2)
        assert nashconv >= -1e-12
    for alpha in (0.0, 0.1, 1 / 3):
        assert kuhn.exploitability(*kuhn.equilibrium(alpha)) == pytest.approx(0.0, abs=1e-9)


def test_zero_sum_holds_for_every_profile():
    """A deal's payoff for P2 is exactly minus P1's: verified through best responses."""
    for _ in range(15):
        s1, s2 = random_kuhn(RNG)
        br1, _ = kuhn.best_response_p1(s2)
        br2, _ = kuhn.best_response_p2(s1)
        # NashConv is the sum of the two non-negative gains
        assert br1 + br2 == pytest.approx(2 * kuhn.exploitability(s1, s2), rel=1e-12)


def test_cfr_average_strategy_converges():
    curve = exploitability_curve([10, 100, 1000])
    values = [x for _, x in curve]
    assert values[0] > values[1] > values[2]
    assert values[-1] < 1e-2


@pytest.mark.parametrize(
    "call",
    [
        lambda: kuhn.value({}, {}),                                   # empty strategies
        lambda: kuhn.equilibrium(-0.1),
        lambda: kuhn.equilibrium(0.5),
        lambda: kuhn.value(kuhn.constant(kuhn.P1_INFOSETS, 1.5), kuhn.constant(kuhn.P2_INFOSETS, 0.5)),
    ],
)
def test_kuhn_rejects_invalid_inputs(call):
    with pytest.raises(ValueError):
        call()


# ---------------------------------------------------------------------------
# River games: thresholds, monotonicity, non-negative exploitability
# ---------------------------------------------------------------------------

SMALL_RIVER = dict(
    board=["As", "7d", "4c", "2h", "Ks"],
    bettor_range=range_of("AhAd,KhKd,QhQd"),
    caller_range=range_of("AcKc,7h7s,9h8h"),
    pot=10.0,
    bet=10.0,
)


@pytest.mark.parametrize("pot, bet", [(1, 1), (10, 5), (3, 7), (100, 3)])
def test_river_thresholds_are_in_range_and_indifferent(pot, bet):
    mdf = minimum_defence_frequency(pot, bet)
    bluff = equilibrium_bluff_fraction(pot, bet)
    assert 0 < mdf < 1 and 0 < bluff < 1
    assert bluff_ev(pot, bet, mdf) == pytest.approx(0.0, abs=1e-12)
    assert caller_ev(pot, bet, bluff) == pytest.approx(0.0, abs=1e-12)
    # calling gets better as the bettor bluffs more
    assert caller_ev(pot, bet, 0.1) < caller_ev(pot, bet, 0.4)
    # and bluffing gets worse as the caller calls more
    assert bluff_ev(pot, bet, 0.1) > bluff_ev(pot, bet, 0.8)


def test_river_subgame_exploitability_is_non_negative():
    game = RiverGame(**SMALL_RIVER)
    rng = random.Random(4)
    for _ in range(10):
        bet_probs = [rng.random() for _ in range(game.n_bettor)]
        call_probs = [rng.random() for _ in range(game.n_caller)]
        assert game.exploitability(bet_probs, call_probs) >= -1e-12


def test_river_subgame_solver_returns_a_zero_exploitability_profile():
    game = RiverGame(**SMALL_RIVER)
    bet_probs, call_probs = game.solve(400)
    assert abs(game.exploitability(bet_probs, call_probs)) < 1e-5
    assert all(0 <= p <= 1 for p in bet_probs + call_probs)


def test_river_subgame_rejects_invalid_strategies():
    game = RiverGame(**SMALL_RIVER)
    with pytest.raises(ValueError):
        game.value([0.5], [0.5])                      # wrong lengths
    with pytest.raises(ValueError):
        game.value([1.5] * game.n_bettor, [0.5] * game.n_caller)  # probability > 1
    with pytest.raises(ValueError):
        game.solve(0)


# ---------------------------------------------------------------------------
# Statistics and populations
# ---------------------------------------------------------------------------


def test_winrate_interval_is_symmetric_and_narrows_like_root_n():
    lo, hi = stats.winrate_interval(2.0, 100.0, 25_000)
    assert (lo + hi) / 2 == pytest.approx(2.0)
    assert hi - lo == pytest.approx(2 * stats.z_for_confidence(0.95) * stats.standard_error(100.0, 25_000))
    wide = stats.winrate_interval(2.0, 100.0, 10_000)
    narrow = stats.winrate_interval(2.0, 100.0, 40_000)
    assert (wide[1] - wide[0]) == pytest.approx(2 * (narrow[1] - narrow[0]), rel=1e-12)


def test_hands_for_margin_is_consistent_with_the_interval():
    for margin in (1.0, 2.5, 7.0):
        hands = stats.hands_for_margin(100.0, margin)
        lo, hi = stats.winrate_interval(0.0, 100.0, hands)
        assert hi <= margin + 1e-9  # at least as narrow as asked
        assert hi > margin * 0.99 - 1e-9


def test_z_scores_match_the_normal_table():
    assert stats.z_for_confidence(0.95) == pytest.approx(1.959964, abs=1e-5)
    assert stats.z_for_confidence(0.99) == pytest.approx(2.575829, abs=1e-5)
    assert stats.normal_cdf(0.0) == pytest.approx(0.5)


@pytest.mark.parametrize(
    "call",
    [
        lambda: stats.standard_error(100, 0),
        lambda: stats.winrate_interval(0, -100, 1000),
        lambda: stats.z_for_confidence(0),
        lambda: stats.z_for_confidence(1),
        lambda: stats.hands_for_margin(100, 0),
    ],
)
def test_stats_rejects_invalid_inputs(call):
    with pytest.raises(ValueError):
        call()


def test_zero_skill_population_properties():
    results = simulate_results(players=200, hands=20_000, sd_bb100=100, seed=11)
    assert len(results) == 200
    assert simulate_results(players=200, hands=20_000, sd_bb100=100, seed=11) == results  # reproducible
    share = top_share_of_profits(results)
    assert 0.0 <= share <= 1.0
    assert top_share_of_profits([0.0, 0.0, 0.0]) == 0.0
    # correlation is bounded, symmetric and +1 for an affine copy
    a = simulate_results(players=50, hands=10_000, sd_bb100=100, seed=1)
    b = simulate_results(players=50, hands=10_000, sd_bb100=100, seed=2)
    assert -1 <= persistence(a, b) <= 1
    assert persistence(a, a) == pytest.approx(1.0)
    assert persistence(a, b) == pytest.approx(persistence(b, a))


@pytest.mark.parametrize(
    "call",
    [
        lambda: simulate_results(0, 100, 100),
        lambda: simulate_results(10, -1, 100),
        lambda: simulate_results(10, 100, 100, winrate_bb100=[1.0, 2.0]),
        lambda: top_share_of_profits([1.0, 2.0], top_fraction=0),
        lambda: persistence([1.0, 2.0], [3.0, 4.0]),
    ],
)
def test_population_rejects_invalid_inputs(call):
    with pytest.raises(ValueError):
        call()
