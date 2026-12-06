"""Exact verification of multi-action and multi-street trees (issue #31).

Every reference value below is derived independently of ``games.py``:

* the polarised river's equilibrium values are the textbook closed forms
  (bluff ratio b/(P + 2b), minimum defence frequency P/(P + b));
* the two-size polarised river's value is derived by hand in the test;
* Kuhn poker's game value is -1/18 (Kuhn, 1950) and ``kuhn.py`` solves the
  same game by a different code path (pure-strategy enumeration);
* ``subgame.RiverGame`` computes real-card river values, best responses and
  exploitability with its own formulas;
* ``enumerate_value`` walks the tree independently of ``Game.value``.

Benchmark records (node counts, runtime, precision) are asserted here so a
change in the tree size is visible in the diff. Configuration: CPython 3.13,
no optional dependency, no randomness outside the fixed seeds below.
"""

import random
import time
import tracemalloc

import pytest

from poker_claims_lab import games, guarantees, kuhn, subgame
from poker_claims_lab.games import (
    Chance,
    ComplexityError,
    Decision,
    Game,
    GameError,
    Holding,
    Runout,
    Terminal,
    cfr,
    poker_game,
)

POLAR_RANGE = ([Holding("nuts", 1.0), Holding("air", 0.0, 3.0)], [Holding("catcher", 0.5)])


# --------------------------------------------------------------------------
# An independent evaluator: explicit enumeration of every terminal path
# --------------------------------------------------------------------------


def enumerate_value(game, profile, player=0):
    """Expected utility by walking every path and adding its weighted leaves."""
    total = 0.0

    def walk(node, probability):
        nonlocal total
        if isinstance(node, Terminal):
            total += probability * node.utilities[player]
            return
        if isinstance(node, Chance):
            for p, child in zip(node.probabilities, node.children):
                walk(child, probability * p)
            return
        for p, child in zip(profile[node.infoset], node.children):
            if p:
                walk(child, probability * p)

    walk(game.root, 1.0)
    return total


def polar_profile(game):
    """The textbook equilibrium of the polarised river with one pot-sized bet."""
    profile = game.uniform_profile()
    profile["P0-nuts-s1-start"] = (0.0, 1.0)      # bet the nuts
    profile["P0-air-s1-start"] = (5 / 6, 1 / 6)   # bluff 1/6 of the air
    profile["P0-nuts-s1-check|bet1"] = (0.0, 1.0)  # call after checking
    profile["P0-air-s1-check|bet1"] = (1.0, 0.0)  # fold after checking
    profile["P1-catcher-s1-bet1"] = (0.5, 0.5)    # MDF: call half the time
    profile["P1-catcher-s1-check"] = (1.0, 0.0)   # check back
    return profile


# --------------------------------------------------------------------------
# 1. Closed-form reference: one bet size
# --------------------------------------------------------------------------


def test_polar_river_reproduces_the_closed_form():
    """Bettor -1/8 chip, caller +1/8; the caller's pot share is 5/8.

    Derivation: with nuts share q = 1/4 and a pot-sized bet, the caller calls
    with MDF = P/(P+b) = 1/2, which makes the bettor indifferent to bluffing
    (a bluff earns (1-c)P - cB = 0, the same as checking), and the bettor's
    equity is
    q * (P/2 + c*b) + (1-q) * (-P/2) = 1/4 * 1 + 3/4 * (-1/2) = -1/8.
    """
    game = poker_game(POLAR_RANGE, pot=1.0)
    profile = polar_profile(game)
    assert game.value(profile) == pytest.approx((-0.125, 0.125), abs=1e-12)
    assert game.nash_conv(profile) == pytest.approx(0.0, abs=1e-12)
    # The caller's share of the whole pot, the convention of guarantees.py.
    assert game.value(profile)[1] + 0.5 == pytest.approx(0.625)
    assert guarantees.abstraction_report().abstract_guarantee == pytest.approx(0.625)


def test_profile_value_matches_independent_enumeration():
    game = poker_game(POLAR_RANGE, pot=1.0, sizes=(1.0, 2.0))
    profile = game.uniform_profile()
    for player in (0, 1):
        assert game.value(profile)[player] == pytest.approx(enumerate_value(game, profile, player), abs=1e-12)


# --------------------------------------------------------------------------
# 2. Closed-form reference: two bet sizes (multi-action tree)
# --------------------------------------------------------------------------


def test_two_bet_sizes_value_matches_the_hand_derivation():
    """Bettor -1/12 chip, caller +1/12; the caller's pot share is 7/12.

    With sizes 1 and 2 the caller defends each size at its own MDF
    (1/2 and 1/3). The bettor's nuts then prefers the larger size
    (P/2 + c2*2 = 1/2 + 2/3 = 7/6), while the air is indifferent only when
    every size is called at its MDF, so all air checks. That leaves
    1/4 * 7/6 + 3/4 * (-1/2) = -1/12.
    """
    # No bet-behind: this is the game the closed form in guarantees.py solves.
    game = poker_game(POLAR_RANGE, pot=1.0, sizes=(1.0, 2.0), bet_behind=False)
    profile = game.uniform_profile()
    profile["P0-nuts-s1-start"] = (0.0, 0.0, 1.0)      # actions: check, bet1, bet2
    profile["P0-air-s1-start"] = (7 / 9, 0.0, 2 / 9)   # bluff 2/9 of the air, size 2 only
    profile["P1-catcher-s1-bet1"] = (0.5, 0.5)         # unreachable size-1 node
    profile["P1-catcher-s1-bet2"] = (2 / 3, 1 / 3)     # MDF for a 2x pot bet
    assert game.value(profile)[0] == pytest.approx(-1 / 12, abs=1e-12)
    assert game.nash_conv(profile) == pytest.approx(0.0, abs=1e-12)
    assert game.value(profile)[1] + 0.5 == pytest.approx(7 / 12)
    assert guarantees.abstraction_report().full_game_value == pytest.approx(7 / 12)


def test_action_abstraction_cost_is_measured_inside_one_tree():
    """Dropping the 2x bet costs the bettor 1/24 chip per hand.

    The one-size equilibrium, played inside the two-size tree (size 2 never
    used), is worth -1/8; the two-size equilibrium is worth -1/12. The
    difference is the price of the abstraction, measured here rather than
    assumed, and ``nearest_size`` is the rule that would map a 2x bet onto it.
    """
    assert games.nearest_size(2.0, (1.0,)) == 1.0
    assert games.nearest_size(1.4, (1.0, 2.0)) == 1.0
    assert games.nearest_size(1.6, (1.0, 2.0)) == 2.0
    assert games.nearest_size(1.5, (1.0, 2.0)) == 1.0  # ties go to the smaller size
    with pytest.raises(GameError):
        games.nearest_size(1.0, ())

    full = poker_game(POLAR_RANGE, pot=1.0, sizes=(1.0, 2.0), bet_behind=False)
    restricted = full.uniform_profile()
    restricted["P0-nuts-s1-start"] = (0.0, 1.0, 0.0)   # bet size 1 only
    restricted["P0-air-s1-start"] = (5 / 6, 1 / 6, 0.0)
    restricted["P1-catcher-s1-bet1"] = (0.5, 0.5)
    restricted["P1-catcher-s1-bet2"] = (0.0, 1.0)      # unreachable
    assert full.value(restricted)[0] == pytest.approx(-0.125, abs=1e-12)
    assert -1 / 12 - full.value(restricted)[0] == pytest.approx(1 / 24, abs=1e-12)


def test_cfr_converges_towards_the_two_size_value():
    """The average strategy is only an estimate: check both value and residual."""
    game = poker_game(POLAR_RANGE, pot=1.0, sizes=(1.0, 2.0), bet_behind=False)
    profile = cfr(game, iterations=1200)
    assert game.value(profile)[0] == pytest.approx(-1 / 12, abs=0.02)
    assert 0.0 <= game.nash_conv(profile) < 0.15


# --------------------------------------------------------------------------
# 3. A raise can only help the player who gains the option
# --------------------------------------------------------------------------


def test_allowing_a_check_raise_cannot_help_the_bettor():
    """Adding an action to the caller weakly improves the caller's equilibrium.

    A general zero-sum fact: the caller's max-min value cannot fall when
    their action set grows, so the bettor's cannot rise. The exact no-raise
    value is -1/8; the raise game is solved by CFR and bounded on both sides
    by value ± residual.
    """
    with_raise = poker_game(POLAR_RANGE, pot=1.0, raise_to=2.0, max_raises=1, bet_behind=False)
    assert with_raise.infosets["P1-catcher-s1-bet1"] == (1, ("fold", "call", "raise2"))
    profile = cfr(with_raise, iterations=1200)
    bettor_value = with_raise.value(profile)[0]
    residual = with_raise.nash_conv(profile)
    assert residual < 0.05
    # The value of the raise game is bracketed by the profile:
    #   value - BR1_gain  <=  V  <=  value + BR0_gain.
    lower = bettor_value - with_raise.best_response(1, profile).gain
    upper = bettor_value + with_raise.best_response(0, profile).gain
    assert lower <= -0.125 + 1e-3        # V can never exceed the no-raise value
    assert lower <= upper
    # Empirically the bettor does not gain from the caller's extra option.
    assert bettor_value <= -0.125 + 5e-3


# --------------------------------------------------------------------------
# 4. Legal versus clairvoyant best responses
# --------------------------------------------------------------------------


def test_legal_best_response_ignores_the_opponents_cards():
    """The caller cannot see the bettor's holding, so its gain is bounded.

    Against the profile above the caller knows, from the betting line alone,
    that a bet is a bluff 1/3 of the time: calling is worth 0 and folding 0,
    so the legal best response gains nothing (NashConv 0). A response that
    saw the cards would call vs air and fold vs the nuts, and gain
    (3/4)*(+1) = 0.75 on the calling branch alone: strictly more.
    """
    game = poker_game(POLAR_RANGE, pot=1.0)
    profile = polar_profile(game)
    legal = game.best_response(1, profile)
    clairvoyant = game.clairvoyant_best_response(1, profile)
    assert legal.gain == pytest.approx(0.0, abs=1e-12)
    assert clairvoyant == pytest.approx(0.375, abs=1e-12)
    assert clairvoyant > legal.value + 0.1
    assert set(legal.actions) <= set(game.infosets_of(1))


def test_reach_weighting_decides_an_off_path_action():
    """One information set reached by two chance branches: weight by reach.

    Player 1 faces the same public bet after a 90 % branch (calling wins 1)
    and a 10 % branch (calling loses 3). The legal best response must use the
    chance-weighted total, 0.9*1 - 0.1*3 = +0.6, and call; looking at the
    10 % node alone would fold, which is what a clairvoyant response does.
    """
    def faces_bet(u_call_for_p1):
        return Decision(
            1,
            "P1-faces-bet",
            ("fold", "call"),
            (Terminal((0.0, 0.0)), Terminal((-u_call_for_p1, u_call_for_p1))),
        )

    game = Game(
        Chance(
            "deal",
            ("a", "b"),
            (0.9, 0.1),
            (
                Decision(0, "P0-bets-a", ("bet",), (faces_bet(1.0),)),
                Decision(0, "P0-bets-b", ("bet",), (faces_bet(-3.0),)),
            ),
        )
    )
    profile = {"P0-bets-a": (1.0,), "P0-bets-b": (1.0,), "P1-faces-bet": (0.5, 0.5)}
    response = game.best_response(1, profile)
    assert response.actions["P1-faces-bet"] == "call"  # 0.9*1 + 0.1*(-3) > 0
    assert response.value == pytest.approx(0.6)
    # The illegal response folds only on the losing branch: 0.9*1 + 0.1*0.
    assert game.clairvoyant_best_response(1, profile) == pytest.approx(0.9)
    assert response.value < game.clairvoyant_best_response(1, profile)


# --------------------------------------------------------------------------
# 5. Kuhn poker: the generic engine against kuhn.py's explicit solver
# --------------------------------------------------------------------------


def kuhn_tree():
    """Kuhn poker as a generic tree: 6 chance branches, 12 information sets."""
    def showdown(c1, c2, stake):
        win = 1 if c1 > c2 else -1
        return Terminal((stake * win, -stake * win))

    def node(c1, c2, history):
        if history == "":
            return Decision(0, f"P1-{c1}-open", ("check", "bet"), (node(c1, c2, "c"), node(c1, c2, "b")))
        if history == "c":
            return Decision(1, f"P2-{c2}-c", ("check", "bet"), (showdown(c1, c2, 1), node(c1, c2, "cb")))
        if history == "b":
            return Decision(1, f"P2-{c2}-b", ("fold", "call"), (Terminal((1.0, -1.0)), showdown(c1, c2, 2)))
        return Decision(0, f"P1-{c1}-cb", ("fold", "call"), (Terminal((-1.0, 1.0)), showdown(c1, c2, 2)))

    deals = [(a, b) for a in kuhn.CARDS for b in kuhn.CARDS if a != b]
    probabilities = tuple(1 / len(deals) for _ in deals)
    return Game(
        Chance(
            "deal",
            tuple(f"{a}-{b}" for a, b in deals),
            probabilities,
            tuple(node(a, b, "") for a, b in deals),
        ),
        source="Kuhn poker as a generic tree",
    )


def kuhn_profile(s1, s2):
    profile = {}
    for card in kuhn.CARDS:
        p_open = s1[(card, "")]
        p_call = s1[(card, "cb")]
        profile[f"P1-{card}-open"] = (1 - p_open, p_open)
        profile[f"P1-{card}-cb"] = (1 - p_call, p_call)
        p_bet = s2[(card, "c")]
        p_call_bet = s2[(card, "b")]
        profile[f"P2-{card}-c"] = (1 - p_bet, p_bet)
        profile[f"P2-{card}-b"] = (1 - p_call_bet, p_call_bet)
    return profile


def test_kuhn_tree_matches_the_module():
    game = kuhn_tree()
    assert game.stats()["information_sets"] == 12
    assert len(game.infosets_of(0)) == 6 and len(game.infosets_of(1)) == 6
    s1, s2 = kuhn.equilibrium()
    profile = kuhn_profile(s1, s2)
    assert game.value(profile)[0] == pytest.approx(kuhn.value(s1, s2), abs=1e-12)
    assert game.value(profile)[0] == pytest.approx(float(kuhn.GAME_VALUE), abs=1e-12)
    assert game.nash_conv(profile) == pytest.approx(0.0, abs=1e-12)


def test_kuhn_best_responses_match_the_module():
    game = kuhn_tree()
    _, s2 = kuhn.equilibrium()
    s1 = kuhn.constant(kuhn.P1_INFOSETS, 1.0)  # always bet, always call
    profile = kuhn_profile(s1, s2)
    expected_p2, _ = kuhn.best_response_p2(s1)
    assert game.best_response(1, profile).value == pytest.approx(expected_p2, abs=1e-12)
    expected_p1, _ = kuhn.best_response_p1(s2)
    assert game.best_response(0, profile).value == pytest.approx(expected_p1, abs=1e-12)
    assert game.exploitability(profile) == pytest.approx(kuhn.exploitability(s1, s2), abs=1e-12)


def test_kuhn_cfr_converges_to_the_game_value():
    game = kuhn_tree()
    profile = cfr(game, iterations=600)
    assert game.value(profile)[0] == pytest.approx(-1 / 18, abs=0.01)
    assert game.exploitability(profile) < 0.05


# --------------------------------------------------------------------------
# 6. Real cards: cross-check against subgame.RiverGame
# --------------------------------------------------------------------------


def river_game_as_tree(river):
    """The two-action river of ``subgame.py`` as a generic tree.

    ``river._pairs`` holds (bettor index, caller index, weight, u_check,
    u_fold, u_call) with the bettor's utilities; the caller's are the
    negatives. Information sets name only the actor's own combo, so the
    bettor cannot condition on the caller's cards.
    """
    children, probabilities = [], []
    for i, j, weight, u_check, u_fold, u_call in river._pairs:
        call_node = Decision(
            1,
            f"caller-{j}",
            ("fold", "call"),
            (Terminal((u_fold, -u_fold)), Terminal((u_call, -u_call))),
        )
        bet_node = Decision(
            0,
            f"bettor-{i}",
            ("check", "bet"),
            (Terminal((u_check, -u_check)), call_node),
        )
        children.append(bet_node)
        probabilities.append(weight)
    return Game(Chance("deal", tuple(str(k) for k in range(len(children))), tuple(probabilities), tuple(children)))


def test_real_card_river_matches_subgame_module():
    river = subgame.RiverGame(
        ["As", "7d", "4c", "2h", "Ks"],
        subgame.range_of("AhAd,6h5h"),
        subgame.range_of("QcQd"),
        pot=10.0,
        bet=10.0,
    )
    game = river_game_as_tree(river)
    assert game.stats()["information_sets"] == 3  # two bettor combos, one caller combo
    rng = random.Random(20261206)
    for _ in range(5):
        bet_probs = [rng.random() for _ in range(river.n_bettor)]
        call_probs = [rng.random() for _ in range(river.n_caller)]
        profile = {f"bettor-{i}": (1 - p, p) for i, p in enumerate(bet_probs)}
        profile.update({f"caller-{j}": (1 - p, p) for j, p in enumerate(call_probs)})
        assert game.value(profile)[0] == pytest.approx(river.value(bet_probs, call_probs), abs=1e-12)
        assert game.value(profile)[1] == pytest.approx(-river.value(bet_probs, call_probs), abs=1e-12)
        assert game.exploitability(profile) == pytest.approx(river.exploitability(bet_probs, call_probs), abs=1e-12)
        assert game.best_response(0, profile).value == pytest.approx(
            river.best_response_bettor(call_probs)[0], abs=1e-12
        )
        assert game.best_response(1, profile).value == pytest.approx(
            river.best_response_caller(bet_probs)[0], abs=1e-12
        )


# --------------------------------------------------------------------------
# 7. Multi-street trees, blockers, ties and suit symmetry
# --------------------------------------------------------------------------


TURN_HOLDINGS = ([Holding("nut", 1.0), Holding("air", 0.0)], [Holding("catcher", 0.5)])
RUNOUTS = (
    Runout("blank", 0.75, ((1.0, 0.0), (0.5,))),
    Runout("pairs", 0.25, ((0.0, 0.0), (0.5,))),
)


def test_turn_river_checkdown_value_is_hand_computable():
    """No bet size, two streets, one runout: every hand checks down.

    P0's nut wins the blank river (75 %) and loses the paired river (25 %),
    the air always loses: 1/4 * (0.75-0.25) * 0.5 + 3/4 * (-0.5)?  With the
    nut share 1/2 the value is 1/2 * (0.75 - 0.25) * 0.5 - 1/2 * 0.5 = -0.125.
    """
    game = poker_game(TURN_HOLDINGS, pot=1.0, sizes=(), streets=2, runouts=RUNOUTS)
    profile = game.uniform_profile()
    expected = 0.5 * (0.75 * 0.5 + 0.25 * (-0.5)) + 0.5 * (-0.5)
    assert game.value(profile)[0] == pytest.approx(expected, abs=1e-12)
    assert game.value(profile)[0] == pytest.approx(enumerate_value(game, profile), abs=1e-12)
    assert game.nash_conv(profile) == pytest.approx(0.0, abs=1e-12)  # nothing to choose


def test_turn_river_with_sizes_matches_independent_enumeration():
    game = poker_game(TURN_HOLDINGS, pot=1.0, sizes=(1.0,), streets=2, runouts=RUNOUTS)
    profile = game.uniform_profile()
    for player in (0, 1):
        assert game.value(profile)[player] == pytest.approx(enumerate_value(game, profile, player), abs=1e-12)
    response = game.best_response(0, profile)
    assert response.gain >= -1e-12
    assert game.nash_conv(profile) > 0
    # Runout chance is visible in the tree: two public-card branches.
    assert any(isinstance(n, Chance) and n.label == "runout" for n in game._nodes)


def test_equal_strengths_tie_and_split_the_pot():
    # Equal strengths split the pot at showdown; with no bet size nobody can
    # win by folding the other player out, so every line is worth 0.
    game = poker_game(([Holding("a", 1.0)], [Holding("b", 1.0)]), pot=1.0, sizes=())
    assert game.value(game.uniform_profile()) == pytest.approx((0.0, 0.0), abs=1e-12)
    assert game.nash_conv() == pytest.approx(0.0, abs=1e-12)

    # With a bet size available, betting is a pure bluff: the bettor wins the
    # pot whenever the tie is folded, so checking down is not an equilibrium.
    betting = poker_game(([Holding("a", 1.0)], [Holding("b", 1.0)]), pot=1.0)
    checkdown = betting.pure_profile({"P0-a-s1-start": "check", "P1-b-s1-check": "check"})
    assert betting.value(checkdown) == pytest.approx((0.0, 0.0), abs=1e-12)
    assert betting.nash_conv(checkdown) > 0


def test_blockers_remove_deals_and_renormalise_chance():
    # P0's first holding shares a card token with the only opponent holding.
    holdings = (
        [Holding("blocked", 1.0, 1.0, frozenset({"As"})), Holding("free", 0.0, 3.0)],
        [Holding("catcher", 0.5, 1.0, frozenset({"As"}))],
    )
    game = poker_game(holdings, pot=1.0, sizes=(), streets=1)
    root = game.root
    assert isinstance(root, Chance)
    assert root.actions == ("free",)                     # the blocked deal never happens
    assert root.probabilities == pytest.approx((1.0,))
    # No compatible pair at all: the ranges cannot be dealt.
    with pytest.raises(GameError, match="cannot be dealt"):
        poker_game(
            ([Holding("only", 1.0, 1.0, frozenset({"As"}))], [Holding("b", 1.0, 1.0, frozenset({"As"}))]),
            pot=1.0,
        )


def test_suit_isomorphism_gives_identical_values():
    first = poker_game(TURN_HOLDINGS, pot=1.0, sizes=(1.0,), streets=2, runouts=RUNOUTS)
    renamed = poker_game(
        ([Holding("nut_other", 1.0), Holding("air_other", 0.0)], [Holding("catcher_other", 0.5)]),
        pot=1.0,
        sizes=(1.0,),
        streets=2,
        runouts=RUNOUTS,
    )
    assert renamed.nodes == first.nodes
    assert renamed.value(renamed.uniform_profile()) == pytest.approx(first.value(first.uniform_profile()), abs=1e-12)
    assert renamed.exploitability(renamed.uniform_profile()) == pytest.approx(
        first.exploitability(first.uniform_profile()), abs=1e-12
    )


# --------------------------------------------------------------------------
# 8. The indexer rejects malformed trees
# --------------------------------------------------------------------------


def test_inconsistent_information_sets_are_rejected():
    """Two nodes at one information set must offer the same actions to one player."""
    tree = Chance(
        "deal",
        ("a", "b"),
        (0.5, 0.5),
        (
            Decision(0, "P0-same", ("bet",), (Terminal((1.0, -1.0)),)),
            Decision(0, "P0-same", ("bet", "check"), (Terminal((1.0, -1.0)), Terminal((0.0, 0.0)))),
        ),
    )

    def index(tree):
        try:
            return Game(tree).validate()
        except GameError as exc:
            return [str(exc)]

    assert any("different legal actions" in p for p in index(tree))

    with pytest.raises(GameError, match="different legal actions"):
        Game(
            Chance(
                "deal",
                ("a", "b"),
                (0.5, 0.5),
                (
                    Decision(0, "P0-same", ("bet",), (Terminal((1.0, -1.0)),)),
                    Decision(0, "P0-same", ("check",), (Terminal((0.0, 0.0)),)),
                ),
            )
        )
    with pytest.raises(GameError, match="mixes players"):
        Game(
            Chance(
                "deal",
                ("a", "b"),
                (0.5, 0.5),
                (
                    Decision(0, "same", ("bet",), (Terminal((1.0, -1.0)),)),
                    Decision(1, "same", ("bet",), (Terminal((1.0, -1.0)),)),
                ),
            )
        )
    with pytest.raises(GameError, match="sum to"):
        Game(Chance("deal", ("a", "b"), (0.5, 0.6), (Terminal((0.0, 0.0)), Terminal((0.0, 0.0)))))
    with pytest.raises(GameError, match="utilities"):
        Game(Terminal((1.0,)))


def test_imperfect_recall_is_rejected():
    """P0's second decision must remember whether P0 chose left or right."""
    with pytest.raises(GameError, match="perfect recall"):
        Game(
            Decision(
                0,
                "P0-first",
                ("left", "right"),
                (
                    Decision(0, "P0-forgets", ("a",), (Terminal((1.0, -1.0)),)),
                    Decision(0, "P0-forgets", ("a",), (Terminal((0.0, 0.0)),)),
                ),
            )
        )


def test_complexity_limit_is_explicit():
    with pytest.raises(ComplexityError):
        poker_game(POLAR_RANGE, pot=1.0, sizes=(1.0, 2.0, 4.0), streets=2, runouts=RUNOUTS, raise_to=2.0,
                   max_raises=1, limit=40)


def test_bad_parameters_are_rejected():
    with pytest.raises(GameError):
        poker_game(POLAR_RANGE, pot=0.0)
    with pytest.raises(GameError):
        poker_game(POLAR_RANGE, pot=1.0, max_raises=2, raise_to=1.0)
    with pytest.raises(GameError):
        poker_game(POLAR_RANGE, pot=1.0, streets=2, runouts=(Runout("x", 0.5, ((1.0, 0.0), (0.5,))),))
    with pytest.raises(GameError):
        poker_game(POLAR_RANGE, pot=1.0, streets=2, runouts=(Runout("x", 1.0, ((1.0,), (0.5,))),))


# --------------------------------------------------------------------------
# 9. Benchmark records: size, memory, runtime, reproducibility
# --------------------------------------------------------------------------


def test_benchmark_record_and_runtime_budget():
    """Tree sizes, memory and runtime of the reference games.

    Recorded on this checkout (CPython 3.13, no optional dependency, no
    network): polar one size 21 nodes / 6 information sets, polar two sizes
    33 / 9, polar check-raise 33 / 9, turn-river with two runouts 129 / 42.
    Building a tree takes 0.1-0.2 ms, evaluating a profile 0.0-0.2 ms and a
    full NashConv (two best responses) 0.1-1.2 ms, so each game gets a 1 s
    budget and a 20 MB peak. Node counts are asserted so a change in the game
    rules shows up in the diff.
    """
    games_to_check = {
        "polar 1 size": (poker_game(POLAR_RANGE, pot=1.0), 21, 6),
        "polar 2 sizes": (poker_game(POLAR_RANGE, pot=1.0, sizes=(1.0, 2.0)), 33, 9),
        "polar check-raise": (poker_game(POLAR_RANGE, pot=1.0, raise_to=2.0, max_raises=1), 33, 9),
        "turn-river": (poker_game(TURN_HOLDINGS, pot=1.0, sizes=(1.0,), streets=2, runouts=RUNOUTS), 129, 42),
    }
    tracemalloc.start()
    start = time.perf_counter()
    for name, (game, nodes, infosets) in games_to_check.items():
        began = time.perf_counter()
        stats = game.stats()
        if nodes is not None:
            assert stats["nodes"] == nodes, name
            assert stats["information_sets"] == infosets, name
        assert stats["precision"].startswith("IEEE 754")
        assert game.is_zero_sum()
        game.value(game.uniform_profile())
        game.nash_conv()
        assert time.perf_counter() - began < 1.0, name
    elapsed = time.perf_counter() - start
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert elapsed < 10.0
    assert peak < 20 * 1024 * 1024
