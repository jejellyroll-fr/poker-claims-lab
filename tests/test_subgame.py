"""Exact river subgame, closed-form reference game, and poker-eval solver outputs."""

import json
import re
from pathlib import Path

import pytest

from poker_claims_lab.backends import pokereval_solver as S
from poker_claims_lab.benchmarks import POLAR_RIVER, polar_closed_form, polar_summary
from poker_claims_lab.claims import repo_root
from poker_claims_lab.subgame import RiverGame, combo, range_of

FIXTURES = sorted((repo_root() / "data" / "pokereval").glob("polar_river_*.txt"))
ANALYTIC_BET = [1, 1, 1] + [0.25] * 6  # all value, 1.5 of 6 air combos
ANALYTIC_CALL = [0.5] * 3


def test_analytic_equilibrium_is_exact():
    game = POLAR_RIVER()
    assert game.exploitability(ANALYTIC_BET, ANALYTIC_CALL) == pytest.approx(0.0, abs=1e-12)
    assert game.value(ANALYTIC_BET, ANALYTIC_CALL) == pytest.approx(0.0, abs=1e-12)


def test_cfr_matches_closed_form():
    game = POLAR_RIVER()
    s = polar_summary(game, *game.solve(2000))
    target = polar_closed_form()
    assert s["bluff_combos"] == pytest.approx(target["bluff_combos"], abs=0.01)
    assert s["call_frequency"] == pytest.approx(target["call_frequency"], abs=0.01)
    assert s["value_bet_frequency"] == pytest.approx(1.0, abs=1e-3)
    assert s["exploitability"] < 1e-3


@pytest.mark.parametrize("pot, bet", [(10, 5), (10, 20)])
def test_cfr_other_bet_sizes(pot, bet):
    game = POLAR_RIVER(pot, bet)
    s = polar_summary(game, *game.solve(3000))
    target = polar_closed_form(pot, bet)
    assert s["bluff_combos"] == pytest.approx(target["bluff_combos"], abs=0.02)
    assert s["call_frequency"] == pytest.approx(target["call_frequency"], abs=0.02)


@pytest.mark.parametrize(
    "bettor, best_value, call",
    [([1, 1, 1] + [0] * 6, 5 / 3, 0.0), ([1] * 9, 5.0, 1.0)],
    ids=["never-bluffs", "bluffs-everything"],
)
def test_gto002_real_cards(bettor, best_value, call):
    game = POLAR_RIVER()
    assert -game.value(bettor, ANALYTIC_CALL) == pytest.approx(0.0, abs=1e-12)
    br_value, br = game.best_response_caller(bettor)
    assert br_value == pytest.approx(best_value)
    assert br == [call] * 3


def test_exploitability_is_never_negative():
    game = POLAR_RIVER()
    for bet in ([0] * 9, [1] * 9, [0.5] * 9):
        for call in ([0] * 3, [1] * 3, [0.3] * 3):
            assert game.exploitability(bet, call) >= -1e-12


def test_card_removal_and_ties():
    # Board straight on the board: every hand plays the board -> split pot.
    game = RiverGame(["6c", "7d", "8h", "9s", "Tc"], range_of("2c3d"), range_of("2h3s"), pot=10, bet=5)
    assert game.value([0.0], [1.0]) == pytest.approx(0.0)
    assert game.value([1.0], [1.0]) == pytest.approx(0.0)
    # Combos that clash with the board are dropped; clashing pairs are excluded.
    game = RiverGame(["As", "7d", "4c", "2h", "Ks"], range_of("AhAd,AsAc"), range_of("AhKh,QdQc"), pot=10, bet=10)
    assert game.n_bettor == 1
    pairs = {(i, j) for i, j, *_ in game._pairs}
    assert pairs == {(0, 1)}  # AhAd vs AhKh share the Ah


def test_range_parsing():
    assert combo("AhKd") == combo("KdAh")
    assert range_of([("AhKd", 2.0), ("QsQd", 0.0)]) == [(combo("AhKd"), 2.0)]
    with pytest.raises(ValueError):
        combo("AhAh")
    with pytest.raises(ValueError):
        RiverGame(["As", "7d", "4c", "2h"], range_of("KhQh"), range_of("QdJd"), pot=10, bet=10)
    with pytest.raises(ValueError):
        POLAR_RIVER().value([0.5] * 8, [0.5] * 3)


# --- poker-eval backend ---------------------------------------------------

def test_tree_uses_absolute_bet():
    tree = S.river_tree(10.0)
    assert tree["betProfiles"] == [{"id": "fixed", "sizes": [10.0], "pot_sizing": False}]
    assert [n["id"] for n in tree["nodes"]] == ["bettor", "caller", "bettor_wins", "showdown"]
    json.dumps(tree)


def test_command_refuses_weighted_ranges():
    game = RiverGame(["As", "7d", "4c", "2h", "Ks"], range_of([("AhAd", 2.0)]), range_of("KhQh"), pot=10, bet=10)
    with pytest.raises(ValueError):
        S.command(game, Path("t.json"), 10, 1, Path("pe-preflop-solve"))


def test_parse_report_rows():
    text = "iterations=200\nguarantee=empirical exploitability_raw=1.5 nash_conv_raw=3.0\n" \
           "step node=1 actor=P1 hand=QcKc pot=20.00 to_call=10.00 actions=fold|call\n" \
           "5s6s\t0\tP2\tcheck=75.0%,bet=25.0%\tcheck=pending\tAs\n" \
           "QcKc\t1\tP1\tfold=50.0%,call=50.0%\tfold=pending\tAs\n"
    r = S.parse_report(text)
    assert r.iterations == 200 and r.reported_exploitability == 1.5 and r.to_call == 10.0
    assert r.bet_probs == {combo("6s5s"): 0.25} and r.call_probs == {combo("KcQc"): 0.5}


def test_parse_report_br_mode_and_command():
    assert S.parse_report("guarantee=nash exploitability_raw=0.5 br_mode=exact\n").br_mode == "exact"
    game = POLAR_RIVER()
    cmd = S.command(game, Path("t.json"), 10, 1, Path("pe-preflop-solve"), br_mode="exact")
    assert cmd[:3] == ["pe-preflop-solve", "--br-mode", "exact"]
    assert "--br-mode" not in S.command(game, Path("t.json"), 10, 1, Path("pe-preflop-solve"))
    with pytest.raises(ValueError):
        S.command(game, Path("t.json"), 10, 1, Path("pe-preflop-solve"), br_mode="clairvoyant")


def test_fixtures_exist():
    assert len(FIXTURES) == 12
    assert sum(p.stem.endswith("_exact") for p in FIXTURES) == 6


@pytest.mark.parametrize("path", FIXTURES, ids=lambda p: p.stem)
def test_pokereval_fixture(path):
    """poker-eval's strategies, re-checked exactly (docs/BENCHMARKS.md)."""
    text = path.read_text(encoding="utf-8")
    assert re.search(r"^# poker-eval revision: [0-9a-f]{40}", text, flags=re.M)
    report = S.parse_report(text)
    iterations = int(re.search(r"_it(\d+)_", path.stem).group(1))
    assert report.iterations == iterations
    assert report.to_call == 10.0
    game = POLAR_RIVER()
    s = polar_summary(game, *S.strategies_for(game, report))
    assert s["value_bet_frequency"] > 0.99
    # The strategies approach the equilibrium as iterations grow.
    assert s["exploitability"] < {2_000: 0.35, 20_000: 0.15, 200_000: 0.05}[iterations]
    # poker-eval reports the NashConv (sum of both gains), twice our exploitability.
    nash_conv = 2 * s["exploitability"]
    if path.stem.endswith("_exact"):
        # The exact measurement (poker-eval #579) agrees, up to the 0.1 % rounding
        # of the frequencies the solver prints.
        assert report.br_mode == "exact"
        assert report.reported_exploitability == pytest.approx(nash_conv, abs=0.01)
    else:
        # The default sampled measurement is clairvoyant: far above the exact value.
        assert report.br_mode == "sampled"
        assert report.reported_exploitability > 5 * nash_conv


@pytest.mark.skipif(S.find_solver() is None, reason="POKER_EVAL_TOOLS not set")
def test_pokereval_live():
    game = POLAR_RIVER()
    report, _ = S.solve(game, iterations=20_000, seed=1)
    assert polar_summary(game, *S.strategies_for(game, report))["exploitability"] < 0.15
