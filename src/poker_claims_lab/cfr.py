"""Vanilla counterfactual regret minimisation (Zinkevich et al., 2007) on Kuhn poker.

Every iteration walks the full game tree for each of the six deals and
updates both players simultaneously. The *average* strategy converges to a
Nash equilibrium; the current strategy need not.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from . import kuhn

# Legal actions at each decision node: (passive, aggressive).
_ACTIONS = {"": ("c", "b"), "c": ("c", "b"), "b": ("f", "c"), "cb": ("f", "c")}
_P1_NODES = ("", "cb")


def _terminal_value(c1: int, c2: int, history: str) -> float | None:
    """P1's payoff at a terminal history, None if the history is not terminal."""
    win = 1 if c1 > c2 else -1
    return {"cc": win, "bf": 1, "bc": 2 * win, "cbf": -1, "cbc": 2 * win}.get(history)


@dataclass
class KuhnCFR:
    regrets: dict = field(default_factory=lambda: {i: [0.0, 0.0] for i in kuhn.P1_INFOSETS + kuhn.P2_INFOSETS})
    strategy_sum: dict = field(default_factory=lambda: {i: [0.0, 0.0] for i in kuhn.P1_INFOSETS + kuhn.P2_INFOSETS})
    iterations: int = 0

    def current(self, infoset) -> tuple[float, float]:
        pos = [max(r, 0.0) for r in self.regrets[infoset]]
        total = sum(pos)
        return (pos[0] / total, pos[1] / total) if total > 0 else (0.5, 0.5)

    def _walk(self, c1: int, c2: int, history: str, reach1: float, reach2: float) -> float:
        terminal = _terminal_value(c1, c2, history)
        if terminal is not None:
            return terminal
        p1_to_act = history in _P1_NODES
        infoset = (c1 if p1_to_act else c2, history)
        sigma = self.current(infoset)
        values = []
        for a, action in enumerate(_ACTIONS[history]):
            if p1_to_act:
                values.append(self._walk(c1, c2, history + action, reach1 * sigma[a], reach2))
            else:
                values.append(self._walk(c1, c2, history + action, reach1, reach2 * sigma[a]))
        node = sigma[0] * values[0] + sigma[1] * values[1]
        sign, opp_reach, own_reach = (1, reach2, reach1) if p1_to_act else (-1, reach1, reach2)
        for a in range(2):
            self.regrets[infoset][a] += opp_reach * sign * (values[a] - node)
            self.strategy_sum[infoset][a] += own_reach * sigma[a]
        return node

    def run(self, iterations: int) -> "KuhnCFR":
        for _ in range(iterations):
            for c1, c2 in kuhn.DEALS:
                self._walk(c1, c2, "", 1.0, 1.0)
            self.iterations += 1
        return self

    def average(self) -> tuple[dict, dict]:
        """Average strategies as kuhn behaviour strategies (P1, P2)."""

        def avg(infoset):
            s = self.strategy_sum[infoset]
            total = s[0] + s[1]
            return s[1] / total if total > 0 else 0.5

        return ({i: avg(i) for i in kuhn.P1_INFOSETS}, {i: avg(i) for i in kuhn.P2_INFOSETS})


def exploitability_curve(checkpoints: list[int]) -> list[tuple[int, float]]:
    """Exploitability of the average strategy after each checkpoint (sorted ascending)."""
    solver = KuhnCFR()
    out = []
    for target in sorted(checkpoints):
        solver.run(target - solver.iterations)
        out.append((target, kuhn.exploitability(*solver.average())))
    return out
