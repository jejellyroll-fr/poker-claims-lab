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
