"""Reference games used to check solvers, with their closed-form answers."""

from __future__ import annotations

from .river import equilibrium_bluff_fraction, minimum_defence_frequency
from .subgame import RiverGame, range_of

POLAR_BOARD = ["As", "7d", "4c", "2h", "Ks"]
POLAR_VALUE = "AhAd,AhAc,AdAc"  # trip aces: beat the bluff-catcher
POLAR_AIR = "6h5h,6d5d,6c5c,6s5s,9h8h,9d8d"  # missed hands: lose to it
POLAR_CATCHER = "KhQh,KdQd,KcQc"  # top pair: beats air, loses to trips


def POLAR_RIVER(pot: float = 10.0, bet: float = 10.0) -> RiverGame:
    """Polarised bettor (3 value combos, 6 air) against 3 bluff-catchers.

    No card in one range blocks the other, so the closed-form toy game of
    :mod:`poker_claims_lab.river` applies exactly: at equilibrium the bettor
    bets all value and enough air for bluffs to be ``bet / (pot + 2 bet)`` of
    the betting range, and the caller calls ``pot / (pot + bet)``.
    """
    return RiverGame(POLAR_BOARD, range_of(f"{POLAR_VALUE},{POLAR_AIR}"), range_of(POLAR_CATCHER), pot=pot, bet=bet)


def polar_closed_form(pot: float = 10.0, bet: float = 10.0) -> dict:
    value = len(POLAR_VALUE.split(","))
    bluff_share = equilibrium_bluff_fraction(pot, bet)
    return {
        "bluff_combos": value * bluff_share / (1 - bluff_share),
        "call_frequency": minimum_defence_frequency(pot, bet),
    }


def polar_summary(game: RiverGame, bet_probs, call_probs) -> dict:
    """Aggregate a strategy the way the closed form states it."""
    n_value = len(POLAR_VALUE.split(","))
    return {
        "value_bet_frequency": sum(bet_probs[:n_value]) / n_value,
        "bluff_combos": sum(bet_probs[n_value:]),
        "call_frequency": sum(call_probs) / len(call_probs),
        "exploitability": game.exploitability(bet_probs, call_probs),
    }
