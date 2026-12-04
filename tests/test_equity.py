import pytest

from poker_claims_lab import equity as E
from poker_claims_lab.backends import pokereval_backend


def cards(s):
    return [E.parse(c) for c in s.split()]


@pytest.mark.parametrize(
    "hand, name",
    [
        ("As Ks Qs Js Ts", "straight flush"),
        ("5d 4d 3d 2d Ad", "straight flush"),
        ("9c 9d 9h 9s 2c", "four of a kind"),
        ("Kc Kd Kh 2s 2c", "full house"),
        ("Ah 9h 7h 4h 2h", "flush"),
        ("5c 4d 3h 2s Ac", "straight"),
        ("7c 7d 7h Ks 2c", "three of a kind"),
        ("7c 7d 2h 2s Kc", "two pair"),
        ("7c 7d 3h 2s Kc", "pair"),
        ("Ac Jd 8h 4s 2c", "high card"),
    ],
)
def test_categories(hand, name):
    assert E.category(hand.split()) == name


def test_ordering():
    assert E.rank5(cards("6c 5d 4h 3s 2c")) > E.rank5(cards("5c 4d 3h 2s Ac"))  # 6-high beats wheel
    assert E.rank5(cards("Kc Kd 3h 3s 2c")) > E.rank5(cards("Qc Qd Jh Js Ac"))
    assert E.rank5(cards("Ac Ad 5h 5s 3c")) > E.rank5(cards("Ac Ad 5h 5s 2c"))  # kicker
    assert E.best_hand(cards("Ah Kh Qh Jh Th 9h 8h")) == (8, 12)


def test_river_is_deterministic():
    assert E.equity([["As", "Ah"], ["Ks", "Kh"]], ["2c", "3d", "4h", "5s", "9c"]) == [1.0, 0.0]


def test_exact_split():
    assert E.equity([["Ah", "Kh"], ["Ad", "Kd"]], ["2c", "7s", "9c"]) == [0.5, 0.5]


def test_turn_outs():
    # One card to come: 8c8d vs QsJh on Ts9d2c3h. QJ wins with any K, 8 (8c/8d gone: 2 left), Q, J.
    eq = E.equity([["Qs", "Jh"], ["8c", "8d"]], ["Ts", "9d", "2c", "3h"])
    outs = 4 + 2 + 3 + 3  # kings, eights, queens, jacks
    assert eq[0] == pytest.approx(outs / 44)


def test_equities_sum_to_one():
    eq = E.equity([["As", "Kd"], ["7h", "7c"], ["Qs", "Qd"]], ["Js", "5d", "2c"])
    assert sum(eq) == pytest.approx(1.0)


def test_preflop_monte_carlo():
    # AA vs KK (two suits shared) is close to 82 % for the aces.
    eq = E.equity([["As", "Ah"], ["Ks", "Kh"]], samples=4000, seed=1)
    assert eq[0] == pytest.approx(0.82, abs=5 * E.monte_carlo_stderr(0.82, 4000))
    assert eq == E.equity([["As", "Ah"], ["Ks", "Kh"]], samples=4000, seed=1)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"hands": [["As", "Ah"]]},
        {"hands": [["As", "Ah"], ["As", "Kh"]]},
        {"hands": [["As", "Ah"], ["Ks", "Kh"]]},  # preflop enumeration too large
        {"hands": [["As", "Ah"], ["Ks", "Kh"]], "samples": 0},
        {"hands": [["Xs", "Ah"], ["Ks", "Kh"]], "board": ["2c", "3c", "4c"]},
    ],
)
def test_invalid(kwargs):
    with pytest.raises(ValueError):
        E.equity(**kwargs)


@pytest.mark.skipif(not pokereval_backend.available(), reason="poker-eval not installed")
@pytest.mark.parametrize(
    "hands, board",
    [
        ([["Qs", "Jh"], ["8c", "8d"]], ["Ts", "9d", "2c"]),
        ([["As", "Kd"], ["7h", "7c"], ["Qs", "Qd"]], ["Js", "5d", "2c", "9h"]),
        ([["Ah", "Kh"], ["Ad", "Kd"]], ["2c", "7s", "9c"]),
    ],
)
def test_matches_pokereval(hands, board):
    ours = E.equity(hands, board)
    theirs = pokereval_backend.equity(hands, board)
    for a, b in zip(ours, theirs):
        assert b <= a + 1e-9 and a - b < pokereval_backend.EV_RESOLUTION
