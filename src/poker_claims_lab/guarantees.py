"""What a solver's equilibrium guarantees, and what it does not (GTO-002).

Four small exact computations, each isolating one condition behind the
sentence "a solver output is a safe default":

1. **Security in two-player zero-sum games (Kuhn poker).** An equilibrium
   strategy guarantees the game value against *every* opponent (its
   security value). A best response maximises winnings against *one*
   opponent and can have a much lower security value. An approximate
   equilibrium keeps a guarantee, degraded by its NashConv.
2. **Multiplayer games (three-player "odd one out").** Equilibrium only
   rules out profitable *unilateral* deviations. Two opponents who deviate
   together, or who simply play a different equilibrium, can push a player
   below their equilibrium payoff. Equilibrium alone guarantees nothing.
3. **Abstraction (polarised river with two bet sizes).** A strategy that is
   an exact equilibrium of an abstract game (one bet size) carries the
   abstract game's guarantee only inside that game. In the full game (two
   sizes) its worst case is lower than both the abstract guarantee and the
   full game's value.
4. **Node locking (opponent model estimated with error).** A best response
   to an *estimated* opponent beats the equilibrium only while the estimate
   is on the right side of the indifference point.

Units and conventions
---------------------
Kuhn values are chips per hand from P1's point of view (P2 gets the
negative); the game value is -1/18. River values are fractions of the pot.

Two residual metrics are used, and they differ by a factor of 2:

* ``nash_conv(s1, s2) = BR1(s2) + BR2(s1)``: the *sum* of what each player
  could gain by switching to a best response. poker-eval's
  ``exploitability_raw`` is a NashConv.
* ``kuhn.exploitability(s1, s2) = nash_conv / 2``: the *average* of the two
  gains, the convention of this repository's Kuhn module.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass
from fractions import Fraction
from typing import Mapping, Sequence

from . import kuhn, river

# --------------------------------------------------------------------------
# 1. Two-player zero-sum: security values in Kuhn poker
# --------------------------------------------------------------------------


def security_p1(s1: kuhn.Strategy) -> float:
    """Worst-case value of ``s1`` for P1: what it earns against P2's best response."""
    return -kuhn.best_response_p2(s1)[0]


def security_p2(s2: kuhn.Strategy) -> float:
    """Worst-case value of ``s2`` for P2, in chips per hand for P2."""
    return -kuhn.best_response_p1(s2)[0]


def nash_conv(s1: kuhn.Strategy, s2: kuhn.Strategy) -> float:
    """Sum of both players' best-response gains, ``BR1(s2) + BR2(s1)``.

    Zero exactly at an equilibrium. Equal to ``2 * kuhn.exploitability``.
    """
    return kuhn.best_response_p1(s2)[0] + kuhn.best_response_p2(s1)[0]


def security_lower_bound_p1(s1: kuhn.Strategy, s2: kuhn.Strategy) -> float:
    """Guarantee P1 keeps when playing ``s1`` from an approximate equilibrium.

    ``security_p1(s1) = v - (BR2(s1) + v) >= v - nash_conv(s1, s2)`` because
    both best-response gains are non-negative. ``v`` is the game value.
    """
    return float(kuhn.GAME_VALUE) - nash_conv(s1, s2)


# --------------------------------------------------------------------------
# 2. Multiplayer: three-player "odd one out"
# --------------------------------------------------------------------------

ODD_ONE_OUT_ACTIONS = ("L", "R")
"""Each of three players picks L or R at the same time.

If all three pick the same side, nobody pays. Otherwise the player alone on
their side (the odd one out) pays 1 to each of the two others. The game is
zero-sum: the three payoffs always add up to 0.
"""


def odd_one_out_payoffs(profile: Sequence[str]) -> tuple[int, int, int]:
    """Payoffs of the three players for a pure profile such as ``("L", "L", "R")``."""
    if len(profile) != 3 or any(a not in ODD_ONE_OUT_ACTIONS for a in profile):
        raise ValueError("profile must be three actions among 'L' and 'R'")
    if len(set(profile)) == 1:
        return (0, 0, 0)
    odd = next(i for i, a in enumerate(profile) if profile.count(a) == 1)
    return tuple(-2 if i == odd else 1 for i in range(3))  # type: ignore[return-value]


def mixed_payoffs(p_left: Sequence[Fraction]) -> tuple[Fraction, Fraction, Fraction]:
    """Exact expected payoffs when player i picks L with probability ``p_left[i]``."""
    totals = [Fraction(0)] * 3
    for profile in itertools.product(ODD_ONE_OUT_ACTIONS, repeat=3):
        prob = Fraction(1)
        for p, a in zip(p_left, profile):
            prob *= p if a == "L" else 1 - p
        for i, x in enumerate(odd_one_out_payoffs(profile)):
            totals[i] += prob * x
    return tuple(totals)  # type: ignore[return-value]


def is_pure_nash(profile: Sequence[str]) -> bool:
    """True if no single player gains by changing only their own action."""
    base = odd_one_out_payoffs(profile)
    for i in range(3):
        for a in ODD_ONE_OUT_ACTIONS:
            deviated = list(profile)
            deviated[i] = a
            if odd_one_out_payoffs(deviated)[i] > base[i]:
                return False
    return True


def pure_nash_equilibria() -> list[tuple[str, str, str]]:
    return [p for p in itertools.product(ODD_ONE_OUT_ACTIONS, repeat=3) if is_pure_nash(p)]


def security_vs_coalition(player: int = 0) -> tuple[Fraction, Fraction]:
    """Best guarantee of ``player`` when the two others act together against them.

    Returns ``(value, p_left)``: the maximin payoff and the probability of L
    that achieves it. The coalition answers with a joint pure action (any
    mix of joint actions is a weighted average of them, so it cannot do
    better). The player's payoff against each joint action is linear in
    ``p_left``; the maximum of their minimum lies at 0, 1 or a crossing.
    """
    others = [i for i in range(3) if i != player]
    lines = []
    for joint in itertools.product(ODD_ONE_OUT_ACTIONS, repeat=2):
        def pay(own: str, joint=joint) -> int:
            profile = [""] * 3
            profile[player] = own
            profile[others[0]], profile[others[1]] = joint
            return odd_one_out_payoffs(profile)[player]

        lines.append((Fraction(pay("R")), Fraction(pay("L") - pay("R"))))  # value at p, = a + b*p
    candidates = {Fraction(0), Fraction(1)}
    for (a1, b1), (a2, b2) in itertools.combinations(lines, 2):
        if b1 != b2:
            p = (a2 - a1) / (b1 - b2)
            if 0 <= p <= 1:
                candidates.add(p)
    return max((min(a + b * p for a, b in lines), p) for p in sorted(candidates))


# --------------------------------------------------------------------------
# 3. Abstraction: polarised river, one bet size in the solver, two in reality
# --------------------------------------------------------------------------

ABSTRACTION_POT = Fraction(1)
ABSTRACTION_NUTS_SHARE = Fraction(1, 4)
ABSTRACT_SIZES = (Fraction(1),)
FULL_SIZES = (Fraction(1), Fraction(2))


def caller_value_vs_best_response(
    call_freq: Mapping[Fraction, Fraction],
    pot: Fraction = ABSTRACTION_POT,
    nuts_share: Fraction = ABSTRACTION_NUTS_SHARE,
) -> Fraction:
    """Caller's worst case, in pots, when the bettor knows ``call_freq``.

    The bettor holds the nuts with probability ``nuts_share`` and air
    otherwise; the caller holds a bluff-catcher. The bettor may check or bet
    any size in ``call_freq`` and picks the best option for each hand:

    * nuts: check wins ``pot``; betting ``b`` wins ``pot + c_b * b``;
    * air: check gives up (0); bluffing ``b`` earns ``(1 - c_b) * pot - c_b * b``.

    The pot is split between the two players, so the caller gets ``pot``
    minus the bettor's value.
    """
    nuts = max([pot] + [pot + c * b for b, c in call_freq.items()])
    air = max([Fraction(0)] + [(1 - c) * pot - c * b for b, c in call_freq.items()])
    return pot - (nuts_share * nuts + (1 - nuts_share) * air)


def mdf_caller(sizes: Sequence[Fraction], pot: Fraction = ABSTRACTION_POT) -> dict[Fraction, Fraction]:
    """Equilibrium caller: calls each size with its minimum defence frequency."""
    return {b: pot / (pot + b) for b in sizes}


@dataclass(frozen=True)
class AbstractionReport:
    abstract_guarantee: Fraction  # caller's guarantee inside the abstract game
    mapped_worst_case: Fraction  # same strategy, 2x pot mapped to 1x pot, full game
    full_game_value: Fraction  # caller's value of the full game

    @property
    def overstatement(self) -> Fraction:
        """How much the abstract guarantee overstates the real worst case."""
        return self.abstract_guarantee - self.mapped_worst_case

    @property
    def loss_vs_full_equilibrium(self) -> Fraction:
        return self.full_game_value - self.mapped_worst_case


def abstraction_report() -> AbstractionReport:
    abstract = mdf_caller(ABSTRACT_SIZES)  # exact equilibrium of the abstract game
    mapped = {b: abstract[ABSTRACT_SIZES[0]] for b in FULL_SIZES}  # any bet is read as a pot bet
    return AbstractionReport(
        abstract_guarantee=caller_value_vs_best_response(abstract),
        mapped_worst_case=caller_value_vs_best_response(mapped),
        full_game_value=caller_value_vs_best_response(mdf_caller(FULL_SIZES)),
    )


# --------------------------------------------------------------------------
# 4. Node locking: a best response to an estimated opponent
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class LockedRow:
    true_bluff_share: float
    locked: float  # EV of the response computed against the estimate
    equilibrium: float  # EV of calling at the minimum defence frequency
    best_response: float  # EV of the best response to the true opponent


def node_lock_sensitivity(
    estimated_bluff_share: float,
    true_bluff_shares: Sequence[float],
    pot: float = 1.0,
    bet: float = 1.0,
) -> tuple[str, list[LockedRow]]:
    """EV of calling (vs folding = 0) for three caller strategies.

    The analyst locks the bettor at ``estimated_bluff_share`` and adopts the
    best response to it (a pure call or a pure fold). Each row is a possible
    *true* bluff share. Values are in pots per bet faced.
    """
    action = river.best_response(pot, bet, estimated_bluff_share)
    if action == "indifferent":
        raise ValueError("the estimate sits at the indifference point; nothing to lock")
    mdf = river.minimum_defence_frequency(pot, bet)
    rows = []
    for share in true_bluff_shares:
        ev_call = river.caller_ev(pot, bet, share)
        rows.append(
            LockedRow(
                true_bluff_share=share,
                locked=ev_call if action == "call" else 0.0,
                equilibrium=mdf * ev_call,
                best_response=max(ev_call, 0.0),
            )
        )
    return action, rows
