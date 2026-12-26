"""Small exact EXP-002 games. Fractions are used throughout the reference walk.

The tree representation and information-set validation come from games.Game.
The reference evaluation and exhaustive pure-policy enumeration are independent
of Game.value, Game.best_response, CFR and any external poker solver. A pure
saddle is required for solve(); it refuses games that need mixed solutions.
"""
from __future__ import annotations

from fractions import Fraction as Q
from itertools import product
from math import prod
from typing import Mapping, Sequence

from .games import Chance, Decision, Game, Terminal

Profile = dict[str, tuple[Q, ...]]


def leaf(value: int) -> Terminal:
    """Hero incremental BB, with opposite utility for the other seat."""
    return Terminal((value, -value))


def choice(player: int, name: str, actions: tuple[str, ...], *children):
    return Decision(player, name, actions, children)


def control(fold: Q, avoidance: bool = False) -> Game:
    """Three stages, with an optional villain exit worth 4 BB to Hero.

    The fold policy is supplied as a lock by the caller, not built into the
    unrestricted tree. The river response is never reached after a check.
    """
    if not 0 <= fold <= 1:
        raise ValueError("fold must be in [0, 1]")
    response = choice(1, "response", ("fold", "call"), leaf(10), leaf(-10))
    river = choice(0, "river", ("check", "bluff"), leaf(0), response)
    if avoidance:
        river = choice(1, "avoidance", ("avoid", "continue"), leaf(4), river)
    turn = choice(0, "turn", ("take", "continue"), leaf(2), river)
    return Game(choice(0, "flop", ("take", "continue"), leaf(3), turn))


def lock_response(fold: Q) -> dict[str, tuple[Q, ...]]:
    if not 0 <= fold <= 1:
        raise ValueError("fold must be in [0, 1]")
    return {"response": (fold, 1 - fold)}


def analytical(fold: Q) -> dict:
    """Independent backward induction for the 3/2 outside-option control."""
    if not 0 <= fold <= 1:
        raise ValueError("fold must be in [0, 1]")
    river_actions = {"check": Q(0), "bluff": 20 * fold - 10}
    river = max(river_actions.values())
    turn_actions = {"take": Q(2), "continue": river}
    turn = max(turn_actions.values())
    flop_actions = {"take": Q(3), "continue": turn}
    flop = max(flop_actions.values())
    actions = {"river": river_actions, "turn": turn_actions, "flop": flop_actions}
    return {
        "values": {"river": river, "turn": turn, "flop": flop},
        "actions": actions,
        "optimal": {stage: tuple(a for a, v in row.items() if v == max(row.values()))
                    for stage, row in actions.items()},
    }


def _validate_profile(game: Game, profile: Mapping[str, Sequence[Q]]) -> None:
    if set(profile) != set(game.infosets):
        raise ValueError("profile must cover exactly the game information sets")
    for name, (_, actions) in game.infosets.items():
        row = profile[name]
        if len(row) != len(actions) or any(p < 0 or p > 1 for p in row) or sum(row) != 1:
            raise ValueError(f"invalid distribution at {name}")


def evaluate(game: Game, profile: Mapping[str, Sequence[Q]]) -> Q:
    """Exact Hero utility for a complete behavioral profile."""
    _validate_profile(game, profile)

    def visit(node):
        if isinstance(node, Terminal):
            return Q(node.utilities[0])
        probs = node.probabilities if isinstance(node, Chance) else profile[node.infoset]
        return sum((Q(p) * visit(c) for p, c in zip(probs, node.children)), Q(0))

    return visit(game.root)


def diagnostics(game: Game, profile: Mapping[str, Sequence[Q]]) -> dict:
    """Reach and Hero action values, with counterfactual reach excluding actor.

    The conditional action value is weighted by opponent and chance reach.
    Zero counterfactual reach has no conditional value. Own reach may be zero
    while counterfactual reach is positive.
    """
    _validate_profile(game, profile)
    rows = {name: {"reach": Q(0), "counterfactual_reach": Q(0),
                   "weighted_actions": [Q(0)] * len(actions)}
            for name, (_, actions) in game.infosets.items()}
    terminal_mass = Q(0)

    def visit(node, r0, r1, chance):
        nonlocal terminal_mass
        if isinstance(node, Terminal):
            terminal_mass += r0 * r1 * chance
            return Q(node.utilities[0])
        if isinstance(node, Chance):
            return sum((Q(p) * visit(c, r0, r1, chance * p)
                        for p, c in zip(node.probabilities, node.children)), Q(0))
        probs = profile[node.infoset]
        values = [visit(c, r0 * p if node.player == 0 else r0,
                        r1 * p if node.player == 1 else r1, chance)
                  for p, c in zip(probs, node.children)]
        cf = chance * (r1 if node.player == 0 else r0)
        row = rows[node.infoset]
        row["reach"] += r0 * r1 * chance
        row["counterfactual_reach"] += cf
        for i, v in enumerate(values):
            row["weighted_actions"][i] += cf * v
        return sum((p * v for p, v in zip(probs, values)), Q(0))

    value = visit(game.root, Q(1), Q(1), Q(1))
    for name, row in rows.items():
        cf = row["counterfactual_reach"]
        row["conditional_actions"] = tuple(v / cf for v in row.pop("weighted_actions")) if cf else None
        row["counterfactual_actions"] = tuple(v * cf for v in row["conditional_actions"]) if cf else None
        row["hero_value"] = (sum((p * v for p, v in zip(profile[name], row["conditional_actions"])), Q(0))
                             if cf else None)
    return {"root": value, "terminal_mass": terminal_mass, "infosets": rows}


def _policies(game: Game, player: int, locks: Mapping[str, Sequence[Q]]) -> list[Profile]:
    free = [(name, actions) for name, (owner, actions) in sorted(game.infosets.items())
            if owner == player and name not in locks]
    if prod(len(actions) for _, actions in free) > 4096:
        raise ValueError("pure-policy enumeration exceeds the toy game limit")
    return [{name: tuple(Q(i == a) for i in range(len(actions)))
             for (name, actions), a in zip(free, selected)}
            for selected in product(*(range(len(actions)) for _, actions in free))]


def solve(game: Game, locks: Mapping[str, Sequence[Q]] | None = None) -> tuple[Q, Profile]:
    """Enumerate pure free policies with fixed behavioral locks.

    Require a pure saddle in the reduced game. Among saddles prefer the one
    with least counterfactual regret to make off-path choices informative.
    """
    locks = dict(locks or {})
    for name, row in locks.items():
        if name not in game.infosets or len(row) != len(game.infosets[name][1]):
            raise ValueError(f"unknown or malformed lock {name}")
        if any(p < 0 or p > 1 for p in row) or sum(row) != 1:
            raise ValueError(f"invalid lock distribution at {name}")
    heroes, villains = (_policies(game, player, locks) for player in (0, 1))
    matrix = [[evaluate(game, {**h, **v, **locks}) for v in villains] for h in heroes]
    lower = max(min(row) for row in matrix)
    upper = min(max(row[j] for row in matrix) for j in range(len(villains)))
    if lower != upper:
        raise ValueError("no pure saddle; mixed-game solution required")
    candidates = []
    for i, h in enumerate(heroes):
        if min(matrix[i]) != lower:
            continue
        for j, v in enumerate(villains):
            if max(row[j] for row in matrix) != upper:
                continue
            profile = {**h, **v, **locks}
            info = diagnostics(game, profile)["infosets"]
            regret = Q(0)
            for name, (player, _) in game.infosets.items():
                values = info[name]["counterfactual_actions"]
                if name in locks or values is None:
                    continue
                current = sum((p * x for p, x in zip(profile[name], values)), Q(0))
                regret += (max(values) - current) if player == 0 else (current - min(values))
            candidates.append((regret, profile))
    return lower, min(candidates, key=lambda x: x[0])[1]


def class_game(reveal: bool, folds: tuple[Q, Q]) -> Game:
    """Public class at opportunity, or a hidden-class negative control."""
    if any(not 0 <= f <= 1 for f in folds):
        raise ValueError("fold must be in [0, 1]")
    children = []
    for index, f in enumerate(folds):
        outcome = Chance("response", ("fold", "call"), (f, 1 - f), (leaf(10), leaf(-10)))
        children.append(choice(0, f"river-{index}" if reveal else "river",
                               ("check", "bluff"), leaf(0), outcome))
    return Game(Chance("class", ("low", "high"), (Q(1, 5), Q(4, 5)), tuple(children)))


def class_result(reveal: bool, folds: tuple[Q, Q]) -> tuple[Q, Profile]:
    return solve(class_game(reveal, folds))


def mode_results() -> dict:
    """A unrestricted, B river-only constraint, C fully frozen villain."""
    game = control(Q(4, 5), avoidance=True)
    river_lock = lock_response(Q(4, 5))
    modes = {"A": {}, "B": river_lock,
             "C": {**river_lock, "avoidance": (Q(1, 2), Q(1, 2))}}
    out = {}
    for mode, locks in modes.items():
        value, profile = solve(game, locks)
        out[mode] = {"value": value, "profile": profile, "diagnostics": diagnostics(game, profile)}
    return out


def published_outputs() -> dict:
    """Exact compact outputs used by the evidence manifest."""
    lo, hi = analytical(Q(11, 20))["values"], analytical(Q(4, 5))["values"]
    a = class_result(True, (Q(4, 5), Q(4, 5)))[0]
    b = class_result(True, (Q(2, 5), Q(9, 10)))[0]
    hidden = class_result(False, (Q(2, 5), Q(9, 10)))[0]
    modes = mode_results()
    return {"river_gain": hi["river"] - lo["river"], "turn_gain": hi["turn"] - lo["turn"],
            "flop_gain": hi["flop"] - lo["flop"], "class_a": a, "class_b": b,
            "conditioning_gain": b - hidden, "hidden_value": hidden,
            **{f"mode_{key.lower()}": row["value"] for key, row in modes.items()}}


def blocker_classes() -> dict:
    """One-board private-signal example with exact disjoint-combo weights.

    Cards only constrain compatibility. Check is a surrender worth zero and
    a called bet loses 10 in this synthetic decision problem. No claim is made
    about a full hold’em showdown or a real opponent.
    """
    board = ("As", "7d", "4c", "2h", "Ks")
    heroes = (("Qh", "9d"), ("Jh", "8d"))
    villains = (
        (("Tc", "9c"), Q(4), True),
        (("Ac", "Ad"), Q(1), False),
        (("Jh", "Ad"), Q(5), False),
        (("Qh", "8c"), Q(5), True),
    )
    rows = []
    for hero, hero_weight in zip(heroes, (Q(1), Q(4))):
        compatible = [(weight, fold) for cards, weight, fold in villains
                      if len(set((*board, *hero, *cards))) == 9]
        total = sum((w for w, _ in compatible), Q(0))
        folds = sum((w for w, fold in compatible if fold), Q(0))
        rows.append((hero_weight * total, folds / total))
    total = sum((w for w, _ in rows), Q(0))
    weights = tuple(w / total for w, _ in rows)
    folds = tuple(f for _, f in rows)
    return {"weights": weights, "folds": folds,
            "pooled": sum((w * f for w, f in zip(weights, folds)), Q(0))}
