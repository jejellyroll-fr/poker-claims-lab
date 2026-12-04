"""Exact one-street river subgame on real cards.

Two players on a complete board. The *bettor* acts first and checks or bets a
fixed amount; facing a bet, the *caller* folds or calls. A check goes straight
to showdown (no bet behind, no raises). Ranges are weighted lists of hold'em
combos; card removal between the two hands is exact.

The game is small enough to compute everything exactly: expected values,
best responses, exploitability, and an equilibrium by CFR+. That makes it the
reference against which an external solver's output is checked.

Utilities are zero-sum net chips for the bettor, counting the starting pot as
having been put in equally by both players:

    check          share * pot - pot/2
    bet, fold      + pot/2
    bet, call      share * (pot + 2*bet) - pot/2 - bet

where ``share`` is the bettor's share of the pot at showdown (1, 1/2 or 0).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, Sequence

from .equity import best_hand, parse

Combo = frozenset  # frozenset of two card ints


def combo(text: str) -> Combo:
    """``"AhKd"`` -> frozenset of two card ints."""
    text = text.strip()
    if len(text) != 4:
        raise ValueError(f"invalid combo {text!r}")
    cards = frozenset((parse(text[:2]), parse(text[2:])))
    if len(cards) != 2:
        raise ValueError(f"invalid combo {text!r}")
    return cards


def combo_text(c: Combo) -> str:
    from .equity import DECK

    return "".join(DECK[x] for x in sorted(c, reverse=True))


def range_of(spec: str | Iterable[str] | Iterable[tuple[str, float]]) -> list[tuple[Combo, float]]:
    """Weighted combos from ``"AhAd,6h5h"``, a list of strings, or (string, weight) pairs."""
    items = spec.split(",") if isinstance(spec, str) else list(spec)
    out = []
    for item in items:
        name, weight = (item, 1.0) if isinstance(item, str) else item
        if weight < 0:
            raise ValueError("weights must be non-negative")
        if weight > 0:
            out.append((combo(name), float(weight)))
    return out


@dataclass
class RiverGame:
    board: Sequence[str]
    bettor_range: list[tuple[Combo, float]]
    caller_range: list[tuple[Combo, float]]
    pot: float
    bet: float
    _pairs: list = field(init=False, repr=False)

    def __post_init__(self) -> None:
        if len(self.board) != 5:
            raise ValueError("a river board has five cards")
        if self.pot <= 0 or self.bet <= 0:
            raise ValueError("pot and bet must be positive")
        board = [parse(c) for c in self.board]
        if len(set(board)) != 5:
            raise ValueError("duplicate card on the board")
        blocked = set(board)
        self.bettor_range = [(c, w) for c, w in self.bettor_range if not c & blocked]
        self.caller_range = [(c, w) for c, w in self.caller_range if not c & blocked]
        if not self.bettor_range or not self.caller_range:
            raise ValueError("a range is empty once board cards are removed")
        strength_b = [best_hand(list(c) + board) for c, _ in self.bettor_range]
        strength_c = [best_hand(list(c) + board) for c, _ in self.caller_range]
        p, b = self.pot, self.bet
        pairs, total = [], 0.0
        for i, (cb, wb) in enumerate(self.bettor_range):
            for j, (cc, wc) in enumerate(self.caller_range):
                if cb & cc:
                    continue
                share = 1.0 if strength_b[i] > strength_c[j] else 0.5 if strength_b[i] == strength_c[j] else 0.0
                w = wb * wc
                total += w
                pairs.append([i, j, w, share * p - p / 2, p / 2, share * (p + 2 * b) - p / 2 - b])
        if total == 0:
            raise ValueError("no compatible pair of hands")
        for row in pairs:
            row[2] /= total
        self._pairs = pairs

    # -- strategies: bettor -> P(bet) per bettor combo, caller -> P(call) per caller combo

    @property
    def n_bettor(self) -> int:
        return len(self.bettor_range)

    @property
    def n_caller(self) -> int:
        return len(self.caller_range)

    def value(self, bet_probs: Sequence[float], call_probs: Sequence[float]) -> float:
        """Expected net chips for the bettor."""
        self._check(bet_probs, call_probs)
        v = 0.0
        for i, j, w, u_check, u_fold, u_call in self._pairs:
            beta, gamma = bet_probs[i], call_probs[j]
            v += w * ((1 - beta) * u_check + beta * ((1 - gamma) * u_fold + gamma * u_call))
        return v

    def bettor_action_values(self, call_probs: Sequence[float]) -> list[tuple[float, float]]:
        """Per bettor combo: (EV of checking, EV of betting), unnormalised by the combo's reach."""
        out = [[0.0, 0.0] for _ in range(self.n_bettor)]
        for i, j, w, u_check, u_fold, u_call in self._pairs:
            gamma = call_probs[j]
            out[i][0] += w * u_check
            out[i][1] += w * ((1 - gamma) * u_fold + gamma * u_call)
        return [tuple(x) for x in out]

    def caller_action_values(self, bet_probs: Sequence[float]) -> list[tuple[float, float, float]]:
        """Per caller combo, in the caller's utility: (value when checked to, fold, call)."""
        out = [[0.0, 0.0, 0.0] for _ in range(self.n_caller)]
        for i, j, w, u_check, u_fold, u_call in self._pairs:
            beta = bet_probs[i]
            out[j][0] -= w * (1 - beta) * u_check
            out[j][1] -= w * beta * u_fold
            out[j][2] -= w * beta * u_call
        return [tuple(x) for x in out]

    def best_response_bettor(self, call_probs: Sequence[float]) -> tuple[float, list[float]]:
        values = self.bettor_action_values(call_probs)
        strategy = [1.0 if bet > check else 0.0 for check, bet in values]
        return sum(max(check, bet) for check, bet in values), strategy

    def best_response_caller(self, bet_probs: Sequence[float]) -> tuple[float, list[float]]:
        values = self.caller_action_values(bet_probs)
        strategy = [1.0 if call > fold else 0.0 for _, fold, call in values]
        return sum(checked + max(fold, call) for checked, fold, call in values), strategy

    def exploitability(self, bet_probs: Sequence[float], call_probs: Sequence[float]) -> float:
        """Half the NashConv, in chips per hand: zero exactly at an equilibrium."""
        self._check(bet_probs, call_probs)
        br_b, _ = self.best_response_bettor(call_probs)
        br_c, _ = self.best_response_caller(bet_probs)
        return (br_b + br_c) / 2

    def solve(self, iterations: int = 2000) -> tuple[list[float], list[float]]:
        """Equilibrium by CFR+ (alternating updates, linear averaging)."""
        if iterations <= 0:
            raise ValueError("iterations must be positive")
        reg_b = [[0.0, 0.0] for _ in range(self.n_bettor)]
        reg_c = [[0.0, 0.0] for _ in range(self.n_caller)]
        sum_b = [0.0] * self.n_bettor
        sum_c = [0.0] * self.n_caller
        norm = 0.0

        def current(regrets):
            out = []
            for passive, aggressive in regrets:
                total = passive + aggressive
                out.append(aggressive / total if total > 0 else 0.5)
            return out

        for t in range(1, iterations + 1):
            gamma = current(reg_c)
            beta = current(reg_b)
            for i, (check, bet) in enumerate(self.bettor_action_values(gamma)):
                node = (1 - beta[i]) * check + beta[i] * bet
                reg_b[i][0] = max(reg_b[i][0] + check - node, 0.0)
                reg_b[i][1] = max(reg_b[i][1] + bet - node, 0.0)
            beta = current(reg_b)
            for j, (_, fold, call) in enumerate(self.caller_action_values(beta)):
                node = (1 - gamma[j]) * fold + gamma[j] * call
                reg_c[j][0] = max(reg_c[j][0] + fold - node, 0.0)
                reg_c[j][1] = max(reg_c[j][1] + call - node, 0.0)
            gamma = current(reg_c)
            for i in range(self.n_bettor):
                sum_b[i] += t * beta[i]
            for j in range(self.n_caller):
                sum_c[j] += t * gamma[j]
            norm += t
        return [s / norm for s in sum_b], [s / norm for s in sum_c]

    def bettor_index(self, text: str) -> int:
        return self._index(self.bettor_range, text)

    def caller_index(self, text: str) -> int:
        return self._index(self.caller_range, text)

    @staticmethod
    def _index(rng, text):
        target = combo(text)
        for k, (c, _) in enumerate(rng):
            if c == target:
                return k
        raise KeyError(text)

    def _check(self, bet_probs, call_probs) -> None:
        if len(bet_probs) != self.n_bettor or len(call_probs) != self.n_caller:
            raise ValueError("one probability per combo in each range")
        if not all(0.0 <= p <= 1.0 for p in list(bet_probs) + list(call_probs)):
            raise ValueError("probabilities must be in [0, 1]")
