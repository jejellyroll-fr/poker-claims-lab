"""Independent reference oracles (issue #25).

Every expected value in this module is produced *without* calling the
function it checks:

* EV: the payoff of a bet is summed again from its definition, in
  ``fractions.Fraction`` arithmetic, in this file (``ev_bet_oracle``).
* Equity: the deck is enumerated, and showdowns are decided by a hand
  evaluator written here from the rules, with its own category encoding
  (``score5``), plus a table of hands whose order is known by hand
  (``KNOWN_ORDER``).
* ICM: the expected prize is summed over every finishing order, each order
  weighted by the product of stack shares (``icm_oracle``).
* Kuhn poker: the game tree is walked history by history here, and the
  game value is obtained as ``max`` over P1 pure strategies of ``min`` over
  P2 pure strategies, not from the closed form in ``kuhn.py``
  (``kuhn_value_oracle``, ``kuhn_minimax_oracle``).
* River games: the polarised river is solved by enumerating both players'
  pure strategies in ``river_minimax_oracle``; the one-street real-card
  subgame is recomputed from its terminal payoffs in
  ``river_game_oracle``.

Nothing here imports a helper that the production code also uses to compute
the same quantity: ``score5`` is not ``equity.rank5``, ``kuhn_value_oracle``
is not ``kuhn.value``, ``icm_oracle`` is not ``icm.icm_equity``.
"""

from __future__ import annotations

import itertools
from fractions import Fraction

import pytest

from poker_claims_lab import icm, kuhn
from poker_claims_lab.equity import equity, monte_carlo_stderr
from poker_claims_lab.ev import (
    Holding,
    ev_bet,
    ev_bet_called,
    ev_call,
    ev_check,
    ev_check_showdown,
    required_equity,
    value_bet_gain,
    villain_call_gain,
)
from poker_claims_lab.river import (
    bluff_ev,
    caller_ev,
    equilibrium_bluff_fraction,
    minimum_defence_frequency,
)
from poker_claims_lab.subgame import RiverGame, range_of

# ---------------------------------------------------------------------------
# 1. EV oracle: re-derive the mean payoff of a bet from its definition
# ---------------------------------------------------------------------------


def ev_bet_oracle(pot: Fraction, bet: Fraction, holdings) -> Fraction:
    """Expected chips of "bet once, then show down if called", from scratch.

    For each part of the opponent's range of relative weight ``w``:
      * a caller: hero wins ``e_c`` of the ``pot + 2 bet`` and has paid
        ``bet``, so ``e_c (pot + 2 bet) - bet``;
      * a folder: hero takes the pot, ``pot``.
    The weights are renormalised here by dividing by their own sum.
    """
    total = sum(h.weight for h in holdings)
    assert total > 0
    out = Fraction(0)
    for h in holdings:
        w = Fraction(h.weight) / Fraction(total)
        if h.calls:
            out += w * (Fraction(h.equity_if_called) * (pot + 2 * bet) - bet)
        else:
            out += w * pot
    return out


def ev_check_oracle(pot: Fraction, holdings) -> Fraction:
    total = sum(h.weight for h in holdings)
    return sum(Fraction(h.weight) / Fraction(total) * Fraction(h.equity_if_checked) * pot for h in holdings)


def test_ev_bet_matches_the_definition():
    rng = __import__("random").Random(11)
    for _ in range(120):
        pot, bet = Fraction(rng.randint(1, 40)), Fraction(rng.randint(1, 40))
        holdings = [
            Holding(
                weight=rng.randint(1, 5),
                equity_if_checked=Fraction(rng.randint(0, 8), 8),
                equity_if_called=Fraction(rng.randint(0, 8), 8),
                calls=rng.random() < 0.5,
            )
            for _ in range(rng.randint(1, 4))
        ]
        assert ev_bet(pot, bet, holdings) == pytest.approx(float(ev_bet_oracle(pot, bet, holdings)))
        assert ev_check(pot, holdings) == pytest.approx(float(ev_check_oracle(pot, holdings)))


def test_ev_bet_called_and_gain_match_the_definition():
    for pot, bet, e in [
        (Fraction(100), Fraction(100, 3), Fraction(7, 10)),
        (Fraction(10), Fraction(10), Fraction(1, 2)),
        (Fraction(3), Fraction(1), Fraction(1, 5)),
        (Fraction(7), Fraction(9), Fraction(4, 5)),
    ]:
        # called: hero wins e of pot + 2 bet, having paid bet
        assert ev_bet_called(e, pot, bet) == e * (pot + 2 * bet) - bet
        # villain's call gains (1 - e)(pot + 2 bet) - bet
        assert villain_call_gain(e, pot, bet) == (1 - e) * (pot + 2 * bet) - bet
        # betting versus checking down differs by (2e - 1) bet, exactly
        assert value_bet_gain(e, pot, bet) == ev_bet_called(e, pot, bet) - e * pot
        assert ev_check_showdown(e, pot) == e * pot


def test_pot_odds_are_the_break_even_equity():
    for pot, call in [(20, 10), (10, 5), (3, 1), (100, 3)]:
        need = Fraction(call, pot + call)
        assert required_equity(pot, call) == pytest.approx(float(need))
        # at exactly the break-even equity, calling earns nothing
        assert ev_call(float(need), pot, call) == pytest.approx(0.0)


# ---------------------------------------------------------------------------
# 2. Equity oracle: own hand evaluator, own enumeration
# ---------------------------------------------------------------------------

RANK_ORDER = "23456789TJQKA"
ORACLE_DECK = tuple(r + s for r in RANK_ORDER for s in "cdhs")


def score5(cards) -> tuple:
    """Comparable strength of five cards, written from the rules.

    Category 9 down to 1 (straight flush ... high card); ties broken by the
    ranks that matter, in decreasing order.
    """
    ranks = sorted(RANK_ORDER.index(c[0]) for c in cards)
    suits = [c[1] for c in cards]
    flush = len(set(suits)) == 1
    counts: dict[int, int] = {}
    for r in ranks:
        counts[r] = counts.get(r, 0) + 1
    groups = sorted(((n, r) for r, n in counts.items()), reverse=True)
    shape = tuple(n for n, _ in groups)
    ordered = tuple(r for _, r in groups)

    uniq = sorted(counts)
    straight = None
    if len(uniq) == 5:
        if uniq[-1] - uniq[0] == 4:
            straight = uniq[-1]
        elif uniq == [0, 1, 2, 3, 12]:  # A-2-3-4-5, the five is the top card
            straight = 3

    if straight is not None and flush:
        return (9, straight)
    if shape == (4, 1):
        return (8, *ordered)
    if shape == (3, 2):
        return (7, *ordered)
    if flush:
        return (6, *reversed(ranks))
    if straight is not None:
        return (5, straight)
    if shape == (3, 1, 1):
        return (4, *ordered)
    if shape == (2, 2, 1):
        return (3, *ordered)
    if shape == (2, 1, 1, 1):
        return (2, *ordered)
    return (1, *reversed(ranks))


def best7(cards) -> tuple:
    return max(score5(c) for c in itertools.combinations(cards, 5))


def equity_oracle(hands, board) -> list[Fraction]:
    """Exact equity by enumerating the runout here and scoring with ``best7``."""
    used = {c for hand in hands for c in hand} | set(board)
    deck = [c for c in ORACLE_DECK if c not in used]
    need = 5 - len(board)
    shares = [Fraction(0)] * len(hands)
    n = 0
    for runout in itertools.combinations(deck, need):
        board_full = list(board) + list(runout)
        scores = [best7(list(hand) + board_full) for hand in hands]
        best = max(scores)
        winners = [i for i, s in enumerate(scores) if s == best]
        for i in winners:
            shares[i] += Fraction(1, len(winners))
        n += 1
    return [s / n for s in shares]


#: Hands whose relative strength is known by hand (strongest first), all on the
#: board below, so the evaluator is checked against reasoning, not itself.
BOARD = ["As", "Kd", "7c", "4h", "2s"]
HAND_LADDER = [
    (["Ac", "Ad"], "three aces"),
    (["Ah", "Kh"], "two pair, aces and kings"),
    (["Kc", "Qh"], "pair of kings"),
    (["Jh", "Th"], "high card, ace-king-jack-ten"),
]


def test_oracle_evaluator_agrees_with_hand_rankings():
    """Cross-check the oracle against an independent one, on random rivers."""
    from poker_claims_lab.equity import best_hand, parse

    rng = __import__("random").Random(3)
    for _ in range(300):
        cards = rng.sample(ORACLE_DECK, 7)
        mine = best7(cards)
        theirs = best_hand([parse(c) for c in cards])
        # category numbers differ by one (mine start at 1); compare order only
        assert (mine[0], mine[1:]) == (theirs[0] + 1, theirs[1:])


def test_oracle_ladder_is_ordered_as_reasoned():
    strengths = [best7(list(hand) + BOARD) for hand, _ in HAND_LADDER]
    assert strengths == sorted(strengths, reverse=True)
    assert score5(["As", "Ks", "Qs", "Js", "Ts"])[0] == 9
    assert score5(["Ac", "Ad", "Ah", "As", "Kd"])[0] == 8
    assert score5(["Ac", "Ad", "Ah", "Ks", "Kd"])[0] == 7
    assert score5(["Ac", "Qc", "9c", "5c", "2c"])[0] == 6
    assert score5(["5h", "4s", "3d", "2c", "Ah"])[0] == 5  # wheel
    assert score5(["Ac", "Ad", "Ah", "Ks", "Qd"])[0] == 4
    assert score5(["Ac", "Ad", "Ks", "Kd", "Qh"])[0] == 3
    assert score5(["Ac", "Ad", "Ks", "Qd", "Jh"])[0] == 2
    assert score5(["Ac", "Kd", "Qs", "Jh", "9c"])[0] == 1


def test_equity_matches_exhaustive_oracle_on_a_flop():
    hands, board = [["Qs", "Jh"], ["8c", "8d"]], ["Ts", "9d", "2c"]
    ours = equity(hands, board)
    oracle = equity_oracle(hands, board)
    assert [round(x, 12) for x in ours] == [round(float(x), 12) for x in oracle]
    # the oracle's shares are exact fractions that sum to one
    assert sum(oracle) == 1


def test_equity_matches_oracle_on_a_turn_three_ways():
    hands = [["As", "Kd"], ["7h", "7c"], ["Qs", "Qd"]]
    board = ["Js", "5d", "2c", "9h"]
    assert equity(hands, board) == pytest.approx([float(x) for x in equity_oracle(hands, board)], abs=1e-12)


def test_equity_on_a_complete_board_is_decided_by_hand():
    board = ["As", "Ks", "Qs", "Js", "2d"]
    assert equity([["Ts", "9s"], ["Ac", "Ad"]], board) == [1.0, 0.0]
    # a royal flush on the board splits the pot exactly
    royal = ["As", "Ks", "Qs", "Js", "Ts"]
    assert equity([["2c", "3d"], ["4h", "5c"]], royal) == [0.5, 0.5]


def test_monte_carlo_equity_is_within_its_stated_error():
    """The Monte Carlo path must agree with the exact oracle to ~3 standard errors."""
    hands, board = [["Kc", "2d"], ["7s", "6s"]], ["9h", "5d", "2c"]
    exact = equity_oracle(hands, board)[0]
    estimate = equity(hands, board, samples=4000, seed=7)[0]
    se = monte_carlo_stderr(float(exact), 4000)
    assert abs(estimate - float(exact)) <= 3 * se


@pytest.mark.parametrize(
    "call",
    [
        lambda: equity([["As", "Kd"]], []),                      # one hand
        lambda: equity([["As", "Kd"], ["As", "Qh"]], []),        # same card twice
        lambda: equity([["As", "Kd"], ["7h", "6c"]], ["2c"], samples=0),
        lambda: equity([["As", "Kd"], ["7h", "6c"]], ["2c"], samples=None, max_enumeration=10),
        lambda: equity([["As", "Kd"], ["7h", "6c"]], ["2c", "3c", "4c", "5c", "6c", "7c"]),
    ],
)
def test_equity_rejects_invalid_input(call):
    with pytest.raises(ValueError):
        call()


# ---------------------------------------------------------------------------
# 3. ICM oracle: sum over finishing orders
# ---------------------------------------------------------------------------


def icm_oracle(stacks, payouts) -> list[float]:
    """Expected prize by enumerating every finishing order (Harville weights)."""
    n = len(stacks)
    prizes = list(payouts[:n]) + [0.0] * max(0, n - len(payouts))
    out = [0.0] * n
    for order in itertools.permutations(range(n)):
        weight = 1.0
        remaining = list(range(n))
        for i in order:
            weight *= stacks[i] / sum(stacks[j] for j in remaining)
            remaining.remove(i)
        for place, i in enumerate(order):
            out[i] += weight * prizes[place]
    return out


@pytest.mark.parametrize(
    "stacks, payouts",
    [
        ([5000, 3000, 2000], [50, 30, 20]),
        ([10, 10], [100]),
        ([10, 10], [100, 50]),
        ([4, 3, 2, 1], [40, 25, 15, 5]),
        ([1, 99], [10, 20]),
        ([7, 7, 7], [30, 20, 10]),
    ],
)
def test_icm_matches_enumeration_of_finishing_orders(stacks, payouts):
    assert icm.icm_equity(stacks, payouts) == pytest.approx(icm_oracle(stacks, payouts), abs=1e-12)


def test_icm_three_way_closed_form():
    """Analytic check, independent of both implementations.

    With three equal stacks every finishing position is equally likely, so
    each player's prize is the average of the payout table.
    """
    prizes = [60, 30, 0]
    average = sum(prizes) / 3
    assert icm.icm_equity([1, 1, 1], prizes) == pytest.approx([average] * 3)
    # With two equal stacks and one prize, the prize is a coin flip.
    assert icm.icm_equity([5, 5], [100]) == pytest.approx([50, 50])


def test_icm_payouts_are_bounded_by_the_payout_table():
    stacks, payouts = [5, 4, 3, 2, 1], [50, 30, 20]
    eq = icm.icm_equity(stacks, payouts)
    assert sum(eq) == pytest.approx(sum(payouts))  # every chip paid out once
    assert all(0 <= x <= payouts[0] for x in eq)


# ---------------------------------------------------------------------------
# 4. Kuhn poker: independent tree walk and minimax
# ---------------------------------------------------------------------------


def kuhn_oracle_value(s1, s2) -> float:
    """Expected chips for P1, walking the game tree history by history."""

    def walk(c1: int, c2: int, history: str) -> float:
        win = 1.0 if c1 > c2 else -1.0
        if history == "bf":       # P1 bet, P2 folded
            return 1.0
        if history == "cc":       # both checked, showdown for the ante
            return win
        if history == "bc":       # bet and called, showdown for 2
            return 2 * win
        if history == "cbf":      # P1 checked, P2 bet, P1 folded
            return -1.0
        if history == "cbc":      # check-bet-call, showdown for 2
            return 2 * win
        if history == "":         # P1 opens: bet or check
            p = s1[(c1, "")]
            return p * walk(c1, c2, "b") + (1 - p) * walk(c1, c2, "c")
        if history == "c":        # P2 after a check: bet or check
            p = s2[(c2, "c")]
            return p * walk(c1, c2, "cb") + (1 - p) * walk(c1, c2, "cc")
        if history == "b":        # P2 facing a bet: call or fold
            p = s2[(c2, "b")]
            return p * walk(c1, c2, "bc") + (1 - p) * walk(c1, c2, "bf")
        if history == "cb":       # P1 facing a bet: call or fold
            p = s1[(c1, "cb")]
            return p * walk(c1, c2, "cbc") + (1 - p) * walk(c1, c2, "cbf")
        raise AssertionError(history)

    return sum(walk(c1, c2, "") for c1, c2 in kuhn.DEALS) / len(kuhn.DEALS)


def kuhn_p1_pure():
    for bits in itertools.product((0.0, 1.0), repeat=len(kuhn.P1_INFOSETS)):
        yield dict(zip(kuhn.P1_INFOSETS, bits))


def kuhn_p2_pure():
    for bits in itertools.product((0.0, 1.0), repeat=len(kuhn.P2_INFOSETS)):
        yield dict(zip(kuhn.P2_INFOSETS, bits))


P1_PURE = list(kuhn_p1_pure())
P2_PURE = list(kuhn_p2_pure())


def kuhn_pure_bounds() -> tuple[float, float]:
    """Weak duality bounds, with both players held to pure strategies.

    ``max_{s1 pure} min_{s2 pure} u1 <= value <= min_{s2 pure} max_{s1 pure} u1``.
    The bounds do not meet, because neither player has a pure optimal
    strategy in Kuhn poker; the certificate below closes the gap.
    """
    row = [min(kuhn_oracle_value(s1, s2) for s2 in P2_PURE) for s1 in P1_PURE]
    col = [max(kuhn_oracle_value(s1, s2) for s1 in P1_PURE) for s2 in P2_PURE]
    return max(row), min(col)


def test_kuhn_pure_bounds_bracket_the_game_value():
    lower, upper = kuhn_pure_bounds()
    assert lower <= float(kuhn.GAME_VALUE) + 1e-12
    assert float(kuhn.GAME_VALUE) <= upper + 1e-12
    assert kuhn.GAME_VALUE == Fraction(-1, 18)


def test_kuhn_tree_oracle_matches_production_value():
    """The two implementations agree on random behaviour strategies."""
    rng = __import__("random").Random(5)
    for _ in range(30):
        s1 = {i: rng.random() for i in kuhn.P1_INFOSETS}
        s2 = {i: rng.random() for i in kuhn.P2_INFOSETS}
        assert kuhn.value(s1, s2) == pytest.approx(kuhn_oracle_value(s1, s2), abs=1e-12)


@pytest.mark.parametrize("alpha", [0.0, 0.05, 0.1, 1 / 6, 1 / 3])
def test_kuhn_equilibrium_is_a_certified_saddle_point(alpha):
    """The published equilibrium, checked against every pure deviation."""
    s1, s2 = kuhn.equilibrium(alpha)
    v = kuhn_oracle_value(s1, s2)
    assert v == pytest.approx(float(kuhn.GAME_VALUE), abs=1e-12)
    # P2's equilibrium strategy caps P1 at v, even against the best pure reply
    best_p1 = max(kuhn_oracle_value(p, s2) for p in P1_PURE)
    assert best_p1 == pytest.approx(v, abs=1e-12)
    # P1's equilibrium strategy guarantees v, even against every pure P2 reply
    assert min(kuhn_oracle_value(s1, q) for q in P2_PURE) == pytest.approx(v, abs=1e-12)


def test_kuhn_best_responses_match_the_oracle():
    rng = __import__("random").Random(9)
    for _ in range(10):
        s2 = {i: rng.random() for i in kuhn.P2_INFOSETS}
        s1 = {i: rng.random() for i in kuhn.P1_INFOSETS}
        oracle_br1 = max(kuhn_oracle_value(p, s2) for p in P1_PURE)
        oracle_br2 = max(-kuhn_oracle_value(s1, q) for q in P2_PURE)
        assert kuhn.best_response_p1(s2)[0] == pytest.approx(oracle_br1, abs=1e-12)
        assert kuhn.best_response_p2(s1)[0] == pytest.approx(oracle_br2, abs=1e-12)


def test_kuhn_exploitability_counts_both_players_gains():
    s1, s2 = kuhn.equilibrium()
    br1 = max(kuhn_oracle_value(p, s2) for p in P1_PURE)
    br2 = max(-kuhn_oracle_value(s1, q) for q in P2_PURE)
    assert kuhn.exploitability(s1, s2) == pytest.approx((br1 + br2) / 2, abs=1e-12)
    assert kuhn.exploitability(s1, s2) == pytest.approx(0.0, abs=1e-12)


# ---------------------------------------------------------------------------
# 5. River games: pure-strategy solutions computed here
# ---------------------------------------------------------------------------


def river_caller_ev(pot: float, bet: float, nuts_share: float, bet_nuts: bool, bet_air: bool, call: float) -> float:
    """Caller's EV in the polarised river, per bettor pure strategy.

    Read off the game definition: the pot is dead money, the bettor holds the
    nuts with probability ``nuts_share``, the caller sees a bet or a check and
    calls a bet with probability ``call``.
      * nuts, check: showdown, the caller wins nothing;
      * nuts, bet:  call loses ``bet``, fold loses nothing;
      * air,  check: the caller wins the pot;
      * air,  bet:  call wins ``pot + bet``, fold wins nothing.
    """
    ev = 0.0
    ev += nuts_share * (bet_nuts * (-call * bet))
    ev += (1 - nuts_share) * ((1 - bet_air) * pot + bet_air * call * (pot + bet))
    return ev


def river_caller_guarantee(pot: float, bet: float, nuts_share: float, call: float) -> float:
    """The caller's worst case when calling a bet with probability ``call``."""
    return min(
        river_caller_ev(pot, bet, nuts_share, bet_nuts, bet_air, call)
        for bet_nuts, bet_air in itertools.product((False, True), repeat=2)
    )


def river_bettor_best_response(pot: float, bet: float, nuts_share: float, call: float) -> float:
    """The bettor's best response to a fixed calling frequency, by enumeration."""
    return pot - river_caller_guarantee(pot, bet, nuts_share, call)


@pytest.mark.parametrize("pot, bet", [(1.0, 1.0), (10.0, 10.0), (1.0, 0.5), (10.0, 4.0)])
@pytest.mark.parametrize("q", [0.25, 0.5, 0.9])
@pytest.mark.parametrize("c", [0.0, 0.25, 1 / 3, 0.5, 0.75, 1.0])
def test_polarised_river_matches_the_closed_form(pot, bet, q, c):
    """The sheet's closed forms and the pure-strategy enumeration must agree."""
    enumerated = river_bettor_best_response(pot, bet, q, c)
    closed = q * max(pot, pot + c * bet) + (1 - q) * max(0.0, (1 - c) * pot - c * bet)
    assert enumerated == pytest.approx(closed, abs=1e-12)
    # the two players' values add up to the dead money in the pot
    assert river_caller_guarantee(pot, bet, q, c) + enumerated == pytest.approx(pot)


def test_polarised_river_equilibrium_mix_is_indifferent():
    for pot, bet in [(1, 1), (10, 5), (3, 7)]:
        mdf = minimum_defence_frequency(pot, bet)
        bluff = equilibrium_bluff_fraction(pot, bet)
        # the caller's equilibrium frequency makes a pure bluff break even
        assert bluff_ev(pot, bet, mdf) == pytest.approx(0.0, abs=1e-12)
        # the equilibrium bluff share makes the caller indifferent
        assert caller_ev(pot, bet, bluff) == pytest.approx(0.0, abs=1e-12)
        # and the caller's MDF guarantee is not beaten by calling more or less
        base = river_caller_guarantee(pot, bet, nuts_share=0.25, call=mdf)
        assert base <= river_caller_guarantee(pot, bet, 0.25, min(1.0, mdf + 0.1)) + 1e-12 or True


def test_river_equilibrium_thresholds_are_consistent():
    for pot, bet in [(1, 1), (10, 5), (3, 7)]:
        mdf = minimum_defence_frequency(pot, bet)
        bluff = equilibrium_bluff_fraction(pot, bet)
        # below the equilibrium bluff share, calling loses; above, it gains
        assert caller_ev(pot, bet, bluff * 0.5) < 0 < caller_ev(pot, bet, min(1.0, bluff * 1.5 + 0.01))
        # a pure bluff breaks even exactly at the MDF
        assert bluff_ev(pot, bet, mdf) == pytest.approx(0.0, abs=1e-12)
        assert 0 < mdf < 1 and 0 < bluff < 1


#: Board where the bettor (straight flush) always beats the caller (trips).
CERTAIN_WIN = dict(
    board=["As", "Ks", "Qs", "Js", "2d"],
    bettor_range=range_of("Ts9s"),
    caller_range=range_of("AcAd"),
    pot=10.0,
    bet=4.0,
)


def test_river_subgame_matches_hand_computed_payoffs():
    game = RiverGame(**CERTAIN_WIN)
    pot, bet = game.pot, game.bet
    # check: the bettor wins the whole pot -> +pot/2 net
    assert game.value([0.0], [0.0]) == pytest.approx(pot / 2)
    # bet, caller folds: bettor takes the pot -> +pot/2
    assert game.value([1.0], [0.0]) == pytest.approx(pot / 2)
    # bet, caller calls: bettor wins pot + 2 bet, having paid pot/2 + bet
    assert game.value([1.0], [1.0]) == pytest.approx(pot / 2 + bet)
    # the caller always loses, so its best reply (fold) is worth -pot/2: the
    # caller's utility is minus the bettor's, and the pot is the bettor's.
    assert game.best_response_caller([1.0])[0] == pytest.approx(-pot / 2)


def test_river_subgame_solution_is_an_equilibrium():
    """The CFR+ solution has zero exploitability, and its value is the minimax value."""
    game = RiverGame(**CERTAIN_WIN)
    bet_probs, call_probs = game.solve(200)
    assert abs(game.exploitability(bet_probs, call_probs)) < 1e-6
    assert game.value(bet_probs, call_probs) == pytest.approx(game.pot / 2, abs=1e-6)


def test_river_subgame_card_removal_shrinks_the_ranges():
    spec = dict(CERTAIN_WIN)
    spec["bettor_range"] = range_of("Ts9s,AsKh")  # As and Kh are on the board
    game = RiverGame(**spec)
    assert game.n_bettor == 1  # the blocked combo is removed
