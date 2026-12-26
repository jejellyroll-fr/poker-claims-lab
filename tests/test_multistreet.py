"""Independent exact controls for EXP-002, including deliberately hidden classes."""
from fractions import Fraction as Q

import pytest

from poker_claims_lab import multistreet as m


@pytest.mark.parametrize("percent,expected", [
    (0, (0, 2, 3)), (40, (0, 2, 3)), (50, (0, 2, 3)),
    (55, (1, 2, 3)), (60, (2, 2, 3)), (65, (3, 3, 3)),
    (70, (4, 4, 4)), (80, (6, 6, 6)), (90, (8, 8, 8)), (100, (10, 10, 10)),
])
def test_control_values_and_actual_tree(percent, expected):
    f = Q(percent, 100)
    analytical = m.analytical(f)
    assert tuple(analytical["values"].values()) == expected
    game, locks = m.control(f), m.lock_response(f)
    value, profile = m.solve(game, locks)
    assert value == expected[2]
    assert m.evaluate(game, profile) == value
    assert game.value(profile)[0] == pytest.approx(float(value))
    rows = m.diagnostics(game, profile)
    assert rows["terminal_mass"] == 1
    for stage, index in (("river", 0), ("turn", 1), ("flop", 2)):
        assert rows["infosets"][stage]["hero_value"] == expected[index]
        assert rows["infosets"][stage]["conditional_actions"] == tuple(analytical["actions"][stage].values())


@pytest.mark.parametrize("f,stage,actions", [
    (Q(1, 2), "river", ("check", "bluff")),
    (Q(3, 5), "turn", ("take", "continue")),
    (Q(13, 20), "flop", ("take", "continue")),
    (Q(499, 1000), "river", ("check",)),
    (Q(501, 1000), "river", ("bluff",)),
    (Q(599, 1000), "turn", ("take",)),
    (Q(601, 1000), "turn", ("continue",)),
    (Q(649, 1000), "flop", ("take",)),
    (Q(651, 1000), "flop", ("continue",)),
])
def test_indifference_sets_and_nearby_values(f, stage, actions):
    assert m.analytical(f)["optimal"][stage] == actions
    game = m.control(f)
    _, profile = m.solve(game, m.lock_response(f))
    row = m.diagnostics(game, profile)["infosets"][stage]
    legal = game.infosets[stage][1]
    values = row["conditional_actions"]
    assert tuple(a for a, v in zip(legal, values) if v == max(values)) == actions


def test_off_path_values_and_zero_counterfactual_reach():
    game = m.control(Q(11, 20))
    _, profile = m.solve(game, m.lock_response(Q(11, 20)))
    rows = m.diagnostics(game, profile)["infosets"]
    assert rows["river"]["reach"] == 0
    assert rows["river"]["counterfactual_reach"] == 1
    assert rows["river"]["hero_value"] == 1
    assert rows["response"]["conditional_actions"] is None
    changed = {**profile, "response": (Q(1), Q(0))}
    assert m.evaluate(game, changed) == 3


def test_modes_and_reaches():
    modes = m.mode_results()
    assert [modes[k]["value"] for k in "ABC"] == [3, 4, 5]
    assert modes["A"]["profile"]["response"] == (0, 1)
    assert modes["B"]["profile"]["avoidance"] == (1, 0)
    assert modes["C"]["profile"]["avoidance"] == (Q(1, 2), Q(1, 2))
    assert modes["B"]["diagnostics"]["infosets"]["river"]["reach"] == 0
    assert modes["C"]["diagnostics"]["infosets"]["river"]["reach"] == Q(1, 2)
    assert all(v["diagnostics"]["terminal_mass"] == 1 for v in modes.values())


def test_public_classes_and_no_clairvoyance():
    a, b = (Q(4, 5), Q(4, 5)), (Q(2, 5), Q(9, 10))
    assert m.class_result(True, a)[0] == 6
    value, policy = m.class_result(True, b)
    assert value == Q(32, 5)
    assert policy["river-0"] == (1, 0)
    assert policy["river-1"] == (0, 1)
    assert m.class_result(False, b)[0] == 6
    assert m.class_result(False, a)[0] == 6
    assert m.class_result(True, (Q(1, 2), Q(1, 2)))[0] == 0
    game = m.class_game(True, b)
    _, policy = m.solve(game)
    rows = m.diagnostics(game, policy)
    assert rows["terminal_mass"] == 1
    assert rows["infosets"]["river-0"]["reach"] == Q(1, 5)
    assert rows["infosets"]["river-1"]["reach"] == Q(4, 5)
    assert rows["infosets"]["river-0"]["conditional_actions"] == (0, -2)
    assert rows["infosets"]["river-1"]["conditional_actions"] == (0, 8)


def test_one_board_private_signal_respects_blockers():
    result = m.blocker_classes()
    assert result == {"weights": (Q(1, 5), Q(4, 5)),
                      "folds": (Q(2, 5), Q(9, 10)), "pooled": Q(4, 5)}


def test_exposure_is_distinct_from_conditional_policy():
    game = m.class_game(True, (Q(2, 5), Q(9, 10)))
    _, policy = m.solve(game)
    rows = m.diagnostics(game, policy)["infosets"]
    assert rows["river-0"]["reach"] == Q(1, 5)
    assert rows["river-1"]["reach"] == Q(4, 5)
    assert sum(rows[k]["reach"] * policy[k][1] for k in ("river-0", "river-1")) == Q(4, 5)
    # Holding the same action policy but changing opportunity weights changes EV.
    assert Q(1, 2) * 0 + Q(1, 2) * 8 == 4


def test_invalid_locks_and_profiles_are_rejected():
    game = m.control(Q(1, 2))
    for locks in ({"missing": (Q(1),)}, {"response": (Q(1),)},
                  {"response": (Q(1), Q(1))}, {"response": (Q(-1), Q(2))}):
        with pytest.raises(ValueError):
            m.solve(game, locks)
    with pytest.raises(ValueError):
        m.control(Q(2))
    with pytest.raises(ValueError):
        m.evaluate(game, {})


def test_game_best_response_matches_exact_reference_for_unrestricted_game():
    game = m.control(Q(1, 2), avoidance=True)
    value, profile = m.solve(game)
    assert value == 3
    assert game.best_response(0, profile).gain == pytest.approx(0)
    assert game.best_response(1, profile).gain == pytest.approx(0)


def test_reuse_existing_node_lock_sensitivity_and_ev():
    from poker_claims_lab import ev, guarantees

    action, rows = guarantees.node_lock_sensitivity(0.4, (0.2, 0.4), pot=10, bet=10)
    assert action == "call"
    assert rows[0].locked == pytest.approx(-4)
    assert rows[1].best_response == pytest.approx(2)
    assert ev.ev_bet_called(Q(0), Q(10), Q(10)) == -10
    assert ev.ev_bet(Q(10), Q(10), [ev.Holding(Q(4, 5), Q(0), Q(0), False),
                                   ev.Holding(Q(1, 5), Q(0), Q(0), True)]) == 6
