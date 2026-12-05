import pytest

from poker_claims_lab.ev import (
    Holding,
    break_even_fold_frequency,
    ev_bet,
    ev_call,
    ev_check,
    required_equity,
    villain_call_price,
)


def test_pot_odds():
    assert required_equity(pot=20, call=10) == pytest.approx(1 / 3)
    assert ev_call(1 / 3, pot=20, call=10) == pytest.approx(0)
    assert break_even_fold_frequency(pot=10, bet=10) == pytest.approx(0.5)
    assert villain_call_price(10, 20) == pytest.approx(0.4)


def test_pure_bluff_break_even():
    pot, bet = 10.0, 5.0
    f = break_even_fold_frequency(pot, bet)
    villain = [Holding(f, 0, 0, calls=False), Holding(1 - f, 0, 0, calls=True)]
    assert ev_bet(pot, bet, villain) == pytest.approx(0.0)


def test_ev001_numbers():
    villain = [Holding(0.5, 0, 0, calls=True), Holding(0.5, 1, 1, calls=False)]
    assert ev_check(10, villain) == pytest.approx(5.0)
    assert ev_bet(10, 20, villain) == pytest.approx(-5.0)


def test_ev002_numbers():
    a = [Holding(0.4, 0.15, 0.15, True), Holding(0.6, 0.98, 0.98, False)]
    b = [Holding(0.2, 0.15, 0.15, True), Holding(0.8, 0.65, 0.65, False)]
    assert (ev_check(10, a), ev_bet(10, 7, a)) == (pytest.approx(6.48), pytest.approx(4.64))
    assert (ev_check(10, b), ev_bet(10, 7, b)) == (pytest.approx(5.50), pytest.approx(7.32))


def test_weights_are_normalised():
    one = [Holding(1, 0.5, 0.5, True)]
    many = [Holding(3, 0.5, 0.5, True)]
    assert ev_bet(10, 5, one) == ev_bet(10, 5, many)


@pytest.mark.parametrize(
    "call",
    [lambda: required_equity(0, 1), lambda: ev_call(1.5, 10, 1), lambda: ev_check(10, [])],
)
def test_invalid_inputs(call):
    with pytest.raises(ValueError):
        call()


# --- EV-003: a profitable call does not make a value bet useless -------------

from fractions import Fraction as F  # noqa: E402

from poker_claims_lab.ev import (  # noqa: E402
    ev_bet_called,
    ev_check_showdown,
    mutual_profit_interval,
    value_bet_gain,
    villain_call_gain,
)

POT3, BET3, E3 = F(100), F(100, 3), F(7, 10)


def test_ev003_exact_numbers():
    assert villain_call_gain(E3, POT3, BET3) == F(50, 3)
    assert ev_check_showdown(E3, POT3) == 70
    assert ev_bet_called(E3, POT3, BET3) == F(250, 3)
    assert value_bet_gain(E3, POT3, BET3) == F(40, 3)
    assert villain_call_price(POT3, BET3) == F(1, 5)


def test_ev003_outcomes_share_the_pot():
    # From the decision point the three outcomes split the same pot of 100:
    # villain's call gains only against folding, not against a hero check.
    called = ev_bet_called(E3, POT3, BET3)
    assert called + villain_call_gain(E3, POT3, BET3) == POT3
    assert villain_call_gain(E3, POT3, BET3) < (1 - E3) * POT3


def test_ev003_interval():
    assert mutual_profit_interval(POT3, BET3) == (F(1, 2), F(4, 5))
    assert mutual_profit_interval(10.0, 10.0) == pytest.approx((0.5, 2 / 3))


@pytest.mark.parametrize("pot, bet", [(F(100), F(100, 3)), (F(10), F(10)), (F(1), F(50)), (F(7), F(1, 9))])
def test_ev003_interval_matches_both_inequalities(pot, bet):
    low, high = mutual_profit_interval(pot, bet)
    assert low < high  # never empty when pot > 0
    for k in range(0, 201):
        e = F(k, 200)
        both = value_bet_gain(e, pot, bet) > 0 and villain_call_gain(e, pot, bet) > 0
        assert both == (low < e < high)


def test_ev003_boundaries_are_not_strict():
    low, high = mutual_profit_interval(POT3, BET3)
    assert value_bet_gain(low, POT3, BET3) == 0  # e = 1/2: betting ties with checking
    assert villain_call_gain(low, POT3, BET3) > 0
    assert villain_call_gain(high, POT3, BET3) == 0  # e = 4/5: calling ties with folding
    assert value_bet_gain(high, POT3, BET3) > 0


@pytest.mark.parametrize(
    "call",
    [lambda: villain_call_gain(F(3, 2), 100, 10), lambda: ev_bet_called(0.5, 100, 0), lambda: mutual_profit_interval(0, 10)],
)
def test_ev003_invalid_inputs(call):
    with pytest.raises(ValueError):
        call()
