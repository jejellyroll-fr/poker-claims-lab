"""Small extensive-form games, solved and verified exactly (issue #31).

``river.py`` and ``subgame.py`` verify one street with a fixed bet and no
raises. This module generalises just enough to check multi-action and
multi-street trees, and to make the difference between *legal* and
*clairvoyant* best responses measurable.

The representation
------------------
A game is a tree of three node kinds:

``Terminal``
    a leaf, with one utility per player. Utilities are net chips (zero-sum
    games add up to 0 at every leaf).
``Chance``
    a nature node: branches with probabilities that sum to 1.
``Decision``
    a player, a legal action list, and one child per action. The player
    knows only ``infoset``, never which node of that information set they
    are at. Two nodes share an information set when the acting player's
    private information and the public history are identical.

A behaviour strategy maps each information set to one probability per
action. Because an information set is the unit of choice, a *legal* best
response picks **one action per information set**, even when the opponent's
private cards would suggest different actions at different nodes of it.
A best response that could pick a different action at each node would be
*clairvoyant*: it knows the opponent's cards. It is a useful upper bound and
never a strategy (``clairvoyant_best_response``), and poker-eval's default
sampled best response is exactly that kind of bound (docs/BENCHMARKS.md).

Residual conventions
--------------------
``nash_conv(sigma) = sum over players of (BR_p(sigma) - u_p(sigma))``: the
sum of what each player could gain by switching. ``exploitability`` is
``nash_conv / 2``, the convention of ``kuhn.py`` and ``river.py``;
poker-eval's ``exploitability_raw`` is a NashConv, twice as large.

What exact enumeration covers
-----------------------------
Everything here is exact for the tree it is given: values of profiles, legal
best responses, NashConv. It says nothing about games too large to
enumerate. The builder refuses trees above ``MAX_NODES`` instead of pretending
to scale to full NLHE or PLO, and it supports at most one raise per betting
round and at most two streets: the point is to check a solver on trees whose
exact answer is known, not to replace the solver's own game.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, Mapping, Sequence, Union

#: Hard ceiling on the number of nodes one game may build. A tree this size
#: takes about a second to index, so it bounds both time and memory.
MAX_NODES = 200_000

#: Relative tolerance for chance probabilities and for reading utilities.
TOL = 1e-9


class GameError(ValueError):
    """The game tree is malformed (bad utilities, chances, or information sets)."""


class ComplexityError(GameError):
    """The tree would exceed the documented node limit."""


@dataclass(frozen=True, eq=False)
class Terminal:
    """A leaf: ``utilities[p]`` is player *p*'s payoff in chips."""

    utilities: tuple[float, ...]


@dataclass(frozen=True, eq=False)
class Chance:
    """A nature node. ``probabilities`` and ``actions`` label the branches."""

    label: str
    actions: tuple[str, ...]
    probabilities: tuple[float, ...]
    children: tuple["Node", ...]


@dataclass(frozen=True, eq=False)
class Decision:
    """A player's move. ``infoset`` is everything they know when acting."""

    player: int
    infoset: str
    actions: tuple[str, ...]
    children: tuple["Node", ...]


Node = Union[Terminal, Chance, Decision]


@dataclass(frozen=True)
class InfoSet:
    """One information set: who acts, which actions, and where it sits."""

    player: int
    actions: tuple[str, ...]
    depth: int
    nodes: tuple[Decision, ...] = field(default=(), compare=False)


@dataclass(frozen=True)
class BestResponse:
    """A legal best response to one profile.

    ``value`` is the responder's expected utility, ``gain`` how much it
    improves on the profile's value for them, and ``actions`` the chosen
    action label at every information set they own.
    """

    player: int
    value: float
    gain: float
    actions: dict[str, str]


def _sum(pairs: Iterable[tuple[float, float]]) -> float:
    return sum(p * v for p, v in pairs)


class Game:
    """An indexed extensive-form game tree."""

    def __init__(self, root: Node, players: int = 2, source: str = "", limit: int = MAX_NODES):
        if players < 1:
            raise GameError("a game needs at least one player")
        self.root = root
        self.players = players
        self.source = source
        self.limit = limit
        self._nodes: list[Node] = []
        self._depth_nodes: list[list[Node]] = []
        self._infosets: dict[str, InfoSet] = {}
        self.max_depth = 0
        self._analyse()

    # -- construction and validation --------------------------------------

    def _analyse(self) -> None:
        histories: dict[str, set[tuple[tuple[str, str], ...]]] = {}
        terminals = chances = decisions = 0
        stack: list[tuple[Node, int, tuple, tuple]] = [(self.root, 0, (), ())]
        while stack:
            node, depth, own0, own1 = stack.pop()
            if len(self._nodes) >= self.limit:
                raise ComplexityError(
                    f"the tree exceeds {self.limit} nodes: build a smaller game or raise the limit explicitly"
                )
            self._nodes.append(node)
            while len(self._depth_nodes) <= depth:
                self._depth_nodes.append([])
            self._depth_nodes[depth].append(node)
            self.max_depth = max(self.max_depth, depth)
            if isinstance(node, Terminal):
                terminals += 1
                if len(node.utilities) != self.players:
                    raise GameError(f"terminal with {len(node.utilities)} utilities for {self.players} players")
                if any(not isinstance(u, (int, float)) for u in node.utilities):
                    raise GameError("utilities must be numbers")
                continue
            if isinstance(node, Chance):
                chances += 1
                if not (len(node.children) == len(node.probabilities) == len(node.actions)):
                    raise GameError(f"chance node {node.label!r}: actions, probabilities and children differ in length")
                if any(p < 0 for p in node.probabilities):
                    raise GameError(f"chance node {node.label!r}: negative probability")
                if abs(sum(node.probabilities) - 1.0) > TOL:
                    raise GameError(f"chance node {node.label!r}: probabilities sum to {sum(node.probabilities)}, not 1")
                for child in node.children:
                    stack.append((child, depth + 1, own0, own1))
                continue
            decisions += 1
            if not node.actions:
                raise GameError(f"decision node {node.infoset!r}: no legal action")
            if len(node.actions) != len(node.children):
                raise GameError(f"decision node {node.infoset!r}: actions and children differ in length")
            if not 0 <= node.player < self.players:
                raise GameError(f"decision node {node.infoset!r}: player {node.player} does not exist")
            existing = self._infosets.get(node.infoset)
            if existing is None:
                self._infosets[node.infoset] = InfoSet(node.player, tuple(node.actions), depth, (node,))
            else:
                if existing.player != node.player:
                    raise GameError(f"information set {node.infoset!r} mixes players")
                if existing.actions != tuple(node.actions):
                    raise GameError(
                        f"information set {node.infoset!r} has different legal actions: "
                        f"{existing.actions} and {tuple(node.actions)}"
                    )
                if existing.depth != depth:
                    raise GameError(f"information set {node.infoset!r} appears at depths {existing.depth} and {depth}")
                self._infosets[node.infoset] = InfoSet(
                    existing.player, existing.actions, depth, existing.nodes + (node,)
                )
            own = own0 if node.player == 0 else own1
            histories.setdefault(node.infoset, set()).add(own)
            for action, child in zip(node.actions, node.children):
                step = own + ((node.infoset, action),)
                if node.player == 0:
                    stack.append((child, depth + 1, step, own1))
                else:
                    stack.append((child, depth + 1, own0, step))
        for infoset, seen in histories.items():
            if len(seen) > 1:
                raise GameError(
                    f"information set {infoset!r} is reached with different histories of the player's own moves: "
                    "the game does not have perfect recall"
                )
        self.terminals, self.chances, self.decisions = terminals, chances, decisions
        self._index: dict[int, Node] = {id(n): n for n in self._nodes}

    def validate(self) -> list[str]:
        """Problems found while indexing: always empty for a constructed game.

        Kept so that tests can show the indexer rejecting a bad tree, and so
        that a caller can re-check a deserialised game.
        """
        try:
            probe = Game(self.root, self.players, self.source, self.limit)
        except GameError as exc:
            return [str(exc)]
        return [] if probe.infosets == self.infosets else ["information sets changed between two indexings"]

    @property
    def infosets(self) -> dict[str, tuple[int, tuple[str, ...]]]:
        """Public view: information set id -> (player, legal actions)."""
        return {k: (v.player, v.actions) for k, v in self._infosets.items()}

    @property
    def nodes(self) -> int:
        return len(self._nodes)

    def stats(self) -> dict[str, object]:
        """Benchmark record: sizes, depth, precision and provenance."""
        return {
            "source": self.source,
            "nodes": self.nodes,
            "terminals": self.terminals,
            "chance_nodes": self.chances,
            "decision_nodes": self.decisions,
            "information_sets": len(self._infosets),
            "max_depth": self.max_depth,
            "players": self.players,
            "precision": "IEEE 754 double (Python float)",
        }

    def is_zero_sum(self) -> bool:
        """True when every terminal's utilities add up to 0."""
        return all(abs(sum(n.utilities)) <= TOL for n in self._nodes if isinstance(n, Terminal))

    def infosets_of(self, player: int) -> dict[str, tuple[str, ...]]:
        return {k: v[1] for k, v in self.infosets.items() if v[0] == player}

    # -- profiles ----------------------------------------------------------

    def uniform_profile(self) -> dict[str, tuple[float, ...]]:
        """The strategy that picks each legal action with equal probability."""
        return {k: tuple(1.0 / len(a) for _ in a) for k, (_, a) in self.infosets.items()}

    def pure_profile(self, choices: Mapping[str, str]) -> dict[str, tuple[float, ...]]:
        """A pure profile from ``{infoset: action label}`` (uniform elsewhere)."""
        profile = self.uniform_profile()
        for infoset, action in choices.items():
            player, actions = self.infosets[infoset]
            if action not in actions:
                raise GameError(f"{infoset!r}: {action!r} not in {actions}")
            profile[infoset] = tuple(1.0 if a == action else 0.0 for a in actions)
        return profile

    def _check_profile(self, profile: Mapping[str, Sequence[float]]) -> None:
        missing = sorted(set(self.infosets) - set(profile))
        extra = sorted(set(profile) - set(self.infosets))
        if missing or extra:
            raise GameError(f"profile mismatch: missing {missing[:5]}, unknown {extra[:5]}")
        for infoset, (_, actions) in self.infosets.items():
            probs = profile[infoset]
            if len(probs) != len(actions):
                raise GameError(f"{infoset!r}: {len(probs)} probabilities for {len(actions)} actions")
            if any(p < -TOL or p > 1 + TOL for p in probs):
                raise GameError(f"{infoset!r}: probability outside [0, 1]")
            if abs(sum(probs) - 1.0) > 1e-6:
                raise GameError(f"{infoset!r}: probabilities sum to {sum(probs)}, not 1")

    # -- exact evaluation ---------------------------------------------------

    def value(self, profile: Mapping[str, Sequence[float]]) -> tuple[float, ...]:
        """Expected utility of every player under ``profile``.

        A depth-first walk over the tree; every leaf is weighted by the
        product of the chance probabilities and action probabilities on the
        path to it.
        """
        self._check_profile(profile)
        memo: dict[int, tuple[float, ...]] = {}

        def walk(node: Node) -> tuple[float, ...]:
            key = id(node)
            if key in memo:
                return memo[key]
            if isinstance(node, Terminal):
                out = tuple(float(u) for u in node.utilities)
            elif isinstance(node, Chance):
                out = tuple(
                    _sum((p, walk(c)[i]) for p, c in zip(node.probabilities, node.children))
                    for i in range(self.players)
                )
            else:
                probs = profile[node.infoset]
                values = [walk(c) for c in node.children]
                out = tuple(sum(probs[a] * values[a][i] for a in range(len(probs))) for i in range(self.players))
            memo[key] = out
            return out

        return walk(self.root)

    # -- best responses -----------------------------------------------------

    def _counterfactual_reach(self, player: int, profile: Mapping[str, Sequence[float]]) -> dict[int, float]:
        """Reach of each node excluding ``player``'s own action probabilities.

        This is what a best response must weight an information set's nodes
        by: the responder does not know which of them they are at, so the
        value of an action there is the opponent-and-chance-weighted sum.
        """
        reach: dict[int, float] = {}
        stack: list[tuple[Node, float]] = [(self.root, 1.0)]
        while stack:
            node, r = stack.pop()
            reach[id(node)] = r
            if isinstance(node, Chance):
                for prob, child in zip(node.probabilities, node.children):
                    stack.append((child, r * prob))
            elif isinstance(node, Decision):
                if node.player == player:
                    for child in node.children:
                        stack.append((child, r))
                else:
                    probs = profile[node.infoset]
                    for prob, child in zip(probs, node.children):
                        stack.append((child, r * prob))
        return reach

    def best_response(self, player: int, profile: Mapping[str, Sequence[float]] | None = None) -> BestResponse:
        """A legal best response: one action per information set.

        Deeper information sets are settled first, then shallower ones use
        their values. Because all the nodes of an information set sit at the
        same depth (checked while indexing), grouping by depth is enough, and
        no choice can depend on the opponent's private cards.
        """
        sigma = dict(profile) if profile is not None else self.uniform_profile()
        self._check_profile(sigma)
        if not 0 <= player < self.players:
            raise GameError(f"player {player} does not exist")
        reach = self._counterfactual_reach(player, sigma)
        table: dict[int, float] = {}
        chosen: dict[str, str] = {}
        by_depth_infosets: dict[int, list[str]] = {}
        for infoset, info in self._infosets.items():
            if info.player == player:
                by_depth_infosets.setdefault(info.depth, []).append(infoset)
        for depth in range(self.max_depth, -1, -1):
            for node in self._depth_nodes[depth]:
                if isinstance(node, Terminal):
                    table[id(node)] = float(node.utilities[player])
                elif isinstance(node, Chance):
                    table[id(node)] = _sum(
                        (p, table[id(c)]) for p, c in zip(node.probabilities, node.children)
                    )
                elif node.player != player:
                    probs = sigma[node.infoset]
                    table[id(node)] = sum(p * table[id(c)] for p, c in zip(probs, node.children))
            for infoset in by_depth_infosets.get(depth, []):
                info = self._infosets[infoset]
                totals = [
                    _sum((reach[id(n)], table[id(n.children[a])]) for n in info.nodes)
                    for a in range(len(info.actions))
                ]
                best = max(range(len(info.actions)), key=lambda a: totals[a])
                chosen[infoset] = info.actions[best]
                for n in info.nodes:
                    table[id(n)] = table[id(n.children[best])]
        br_profile = {k: v for k, v in sigma.items()}
        for infoset, action in chosen.items():
            _, actions = self.infosets[infoset]
            br_profile[infoset] = tuple(1.0 if a == action else 0.0 for a in actions)
        value = self.value(br_profile)[player]
        return BestResponse(player, value, value - self.value(sigma)[player], chosen)

    def clairvoyant_best_response(
        self, player: int, profile: Mapping[str, Sequence[float]] | None = None
    ) -> float:
        """Best response allowed to act differently at every *node*.

        This is not a strategy: it conditions on the opponent's private
        cards. It is an upper bound, useful to show how much a sampled best
        response can overstate exploitability (poker-eval's default).
        """
        sigma = dict(profile) if profile is not None else self.uniform_profile()
        self._check_profile(sigma)
        memo: dict[int, float] = {}

        def walk(node: Node) -> float:
            key = id(node)
            if key in memo:
                return memo[key]
            if isinstance(node, Terminal):
                out = float(node.utilities[player])
            elif isinstance(node, Chance):
                out = _sum((p, walk(c)) for p, c in zip(node.probabilities, node.children))
            elif node.player != player:
                probs = sigma[node.infoset]
                out = sum(p * walk(c) for p, c in zip(probs, node.children))
            else:
                out = max(walk(c) for c in node.children)
            memo[key] = out
            return out

        return walk(self.root)

    def nash_conv(self, profile: Mapping[str, Sequence[float]] | None = None) -> float:
        """Sum of every player's gain from switching to a best response.

        Zero exactly at a Nash equilibrium, positive everywhere else. Defined
        for any number of players, but a small NashConv only implies a
        guaranteed floor in a two-player zero-sum game (GTO-002): in a game
        with three players or more it bounds unilateral deviations only.
        """
        sigma = dict(profile) if profile is not None else self.uniform_profile()
        base = self.value(sigma)
        return sum(self.best_response(p, sigma).value - base[p] for p in range(self.players))

    def exploitability(self, profile: Mapping[str, Sequence[float]] | None = None) -> float:
        """``nash_conv / 2``: the average gain, this repository's convention.

        Refused outside two-player zero-sum games: in a game with three
        players (or with rake) the half-NashConv is not a guaranteed floor,
        and reporting it as one is the overstatement GTO-002 warns about.
        """
        if self.players != 2 or not self.is_zero_sum():
            raise GameError("exploitability is a floor only in a two-player zero-sum game")
        return self.nash_conv(profile) / 2


# --------------------------------------------------------------------------
# A generic poker tree: one or two streets, several bet sizes, one raise
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Holding:
    """A private holding, abstracted to a showdown strength and blockers.

    ``strength`` is compared at showdown (higher wins, equal ties);
    ``blocks`` is a set of tokens that another holding cannot share, which
    is how card removal enters the tree. ``weight`` is the chance weight of
    holding it within the range.
    """

    name: str
    strength: float
    weight: float = 1.0
    blocks: frozenset[str] = frozenset()


def nearest_size(size: float, sizes: Sequence[float]) -> float:
    """Map a concrete bet size onto the nearest size a tree offers.

    This is the action-translation rule an abstraction uses. Ties go to the
    smaller size, and the caller should measure the cost of the mapping
    rather than assume it is small: solving the abstract tree and playing the
    mapped strategy in the full tree is exactly what the abstraction
    benchmark of ``guarantees.py`` does.
    """
    if not sizes:
        raise GameError("no abstract size to map onto")
    if size <= 0:
        raise GameError("bet sizes must be positive")
    return min(sizes, key=lambda s: (abs(s - size), s))


@dataclass(frozen=True)
class Runout:
    """A public card between the two streets, with the new strengths it gives."""

    label: str
    probability: float
    strengths: tuple[tuple[float, ...], tuple[float, ...]]




def poker_game(
    holdings: tuple[Sequence[Holding], Sequence[Holding]],
    pot: float,
    sizes: Sequence[float] = (1.0,),
    raise_to: float | None = None,
    max_raises: int = 0,
    streets: int = 1,
    runouts: Sequence[Runout] = (),
    bet_behind: bool = True,
    limit: int = MAX_NODES,
    source: str = "",
) -> Game:
    """Build a two-player street game with explicit chance and sizes.

    Rules, identical on every street: the first player checks or bets one of
    ``sizes``; facing a check the second player checks back, or bets when
    ``bet_behind`` is True (the textbook polarised river has no bet-behind:
    the caller only checks back); facing a bet a player folds, calls, or (up
    to ``max_raises`` times) raises by ``raise_to`` chips on top of the call.
    This builder allows at most one raise per betting round, which keeps the
    tree small enough to enumerate.

    Utilities are net chips, the pot having been put in equally: at a
    showdown of share ``s`` with total pot ``P + c0 + c1``,
    ``u_i = s_i (P + c0 + c1) - P/2 - c_i``; a player who folds loses
    ``P/2 + c_i``. Every leaf is zero-sum.

    There is no stack cap: bets are additional chips and a caller always
    matches. Pass ``streets=2`` and ``runouts`` to model a turn-river tree;
    each runout supplies the strengths of both holdings on the river.

    Information sets name the acting player, their own holding and the public
    history, never the opponent's holding: the tree cannot express
    clairvoyance, and the best response computed on it is legal.
    """
    first, second = tuple(holdings[0]), tuple(holdings[1])
    if pot <= 0:
        raise GameError("the pot must be positive")
    if any(h.weight < 0 for h in first + second):
        raise GameError("holding weights must be non-negative")
    if not first or not second:
        raise GameError("each player needs at least one holding")
    if sum(h.weight for h in first) <= 0 or sum(h.weight for h in second) <= 0:
        raise GameError("each range needs a holding with positive weight")
    if streets not in (1, 2):
        raise GameError("this builder supports one or two streets")
    if max_raises > 1:
        raise GameError("this builder supports at most one raise per betting round")
    if max_raises and raise_to is None:
        raise GameError("raise_to is required when raising is allowed")
    if any(size <= 0 for size in sizes):
        raise GameError("bet sizes must be positive")
    if streets == 2 and runouts and abs(sum(r.probability for r in runouts) - 1.0) > TOL:
        raise GameError(f"runout probabilities sum to {sum(r.probability for r in runouts)}, not 1")
    for runout in runouts:
        if runout.probability < 0:
            raise GameError(f"runout {runout.label!r}: negative probability")
        for player in (0, 1):
            expected = len((first, second)[player])
            if len(runout.strengths[player]) != expected:
                raise GameError(
                    f"runout {runout.label!r}: strengths do not cover every holding of player {player}"
                )

    count = [0]

    def counted(node: Node) -> Node:
        count[0] += 1
        if count[0] > limit:
            raise ComplexityError(
                f"the game exceeds {limit} nodes: reduce sizes, streets or holdings, or raise the limit explicitly"
            )
        return node

    def showdown(strengths: tuple[float, float], contrib: tuple[float, float]) -> Terminal:
        s0, s1 = strengths
        share = 1.0 if s0 > s1 else 0.0 if s0 < s1 else 0.5
        total = pot + contrib[0] + contrib[1]
        return counted(
            Terminal((share * total - pot / 2 - contrib[0], (1 - share) * total - pot / 2 - contrib[1]))
        )

    def folder(folded: int, contrib: tuple[float, float]) -> Terminal:
        lost, won = -pot / 2 - contrib[folded], pot / 2 + contrib[folded]
        return counted(Terminal((lost, won) if folded == 0 else (won, lost)))

    def street_over(
        street: int,
        contrib: tuple[float, float],
        hist: tuple[str, ...],
        strengths: tuple[float, float],
        names: tuple[str, str],
        index: tuple[int, int],
    ) -> Node:
        """Betting round finished: next street (maybe after a card) or showdown."""
        if street >= streets:
            return showdown(strengths, contrib)
        if not runouts:
            return decision(street + 1, contrib, hist, strengths, names, index, 0, 0.0, False, 0)
        return counted(
            Chance(
                "runout",
                tuple(r.label for r in runouts),
                tuple(r.probability for r in runouts),
                tuple(
                    decision(
                        street + 1,
                        contrib,
                        hist + (f"card:{r.label}",),
                        (r.strengths[0][index[0]], r.strengths[1][index[1]]),
                        names,
                        index,
                        0,
                        0.0,
                        False,
                        0,
                    )
                    for r in runouts
                ),
            )
        )

    def decision(
        street: int,
        contrib: tuple[float, float],
        hist: tuple[str, ...],
        strengths: tuple[float, float],
        names: tuple[str, str],
        index: tuple[int, int],
        player: int,
        owed: float,
        checked: bool,
        raises_used: int,
    ) -> Node:
        """A decision node. ``owed`` is what the player must call (0 if none)."""
        infoset = f"P{player}-{names[player]}-s{street}-" + ("|".join(hist) if hist else "start")

        def add(amount: float) -> tuple[float, float]:
            c = list(contrib)
            c[player] += amount
            return (c[0], c[1])

        if owed <= 0:
            if checked and not bet_behind:
                actions = ["check"]
                children_scalar: Node = street_over(
                    street, contrib, hist + ("check",), strengths, names, index
                )
                return counted(Decision(player, infoset, tuple(actions), (children_scalar,)))
            actions = ["check"] + [f"bet{s:g}" for s in sizes]
            if checked:
                children: list[Node] = [street_over(street, contrib, hist + ("check",), strengths, names, index)]
            else:
                children = [
                    decision(street, contrib, hist + ("check",), strengths, names, index, 1 - player, 0.0, True, 0)
                ]
            for size in sizes:
                children.append(
                    decision(
                        street,
                        add(size),
                        hist + (f"bet{size:g}",),
                        strengths,
                        names,
                        index,
                        1 - player,
                        size,
                        False,
                        0,
                    )
                )
        else:
            actions = ["fold", "call"]
            children = [
                folder(player, contrib),
                street_over(street, add(owed), hist + ("call",), strengths, names, index),
            ]
            if raises_used < max_raises:
                assert raise_to is not None
                actions.append(f"raise{raise_to:g}")
                children.append(
                    decision(
                        street,
                        add(owed + raise_to),
                        hist + (f"raise{raise_to:g}",),
                        strengths,
                        names,
                        index,
                        1 - player,
                        raise_to,
                        False,
                        raises_used + 1,
                    )
                )
        return counted(Decision(player, infoset, tuple(actions), tuple(children)))

    branches: list[Node] = []
    branch_probs: list[float] = []
    branch_labels: list[str] = []
    deals = [
        (
            i,
            h0,
            [(j, h1) for j, h1 in enumerate(second) if h1.weight > 0 and h0.blocks.isdisjoint(h1.blocks)],
        )
        for i, h0 in enumerate(first)
        if h0.weight > 0
    ]
    # A holding every opponent blocks is impossible, so it carries no weight.
    deals = [(i, h0, compatible) for i, h0, compatible in deals if compatible]
    total_first = sum(h0.weight for _, h0, _ in deals)
    for i, h0, compatible in deals:
        opponent_total = sum(h1.weight for _, h1 in compatible)
        sub_children: list[Node] = []
        sub_probs: list[float] = []
        sub_labels: list[str] = []
        for j, h1 in compatible:
            sub_children.append(
                decision(
                    1,
                    (0.0, 0.0),
                    (),
                    (h0.strength, h1.strength),
                    (h0.name, h1.name),
                    (i, j),
                    0,
                    0.0,
                    False,
                    0,
                )
            )
            sub_probs.append(h1.weight / opponent_total)
            sub_labels.append(h1.name)
        branches.append(counted(Chance("deal", tuple(sub_labels), tuple(sub_probs), tuple(sub_children))))
        branch_probs.append(h0.weight / total_first)
        branch_labels.append(h0.name)
    if not branches:
        raise GameError("no compatible pair of holdings: the ranges cannot be dealt")
    root = counted(Chance("deal", tuple(branch_labels), tuple(branch_probs), tuple(branches)))
    return Game(
        root,
        players=2,
        source=source or f"{streets}-street game, pot {pot:g}, sizes {tuple(sizes)}",
        limit=limit,
    )


# --------------------------------------------------------------------------
# A small CFR+ solver, to produce a profile whose residual can be measured
# --------------------------------------------------------------------------


def cfr(
    game: Game,
    iterations: int = 1000,
    linear_averaging: bool = True,
) -> dict[str, tuple[float, ...]]:
    """Average strategy of vanilla CFR on a two-player zero-sum ``game``.

    Regret matching per information set, simultaneous updates, and (by
    default) linear averaging (as in ``subgame.py``'s CFR+). The whole
    strategy is frozen at the start of each iteration and regrets are updated
    during the pass; reading updated regrets mid-pass is not CFR and does not
    converge.

    The returned profile is the *average* strategy. Its NashConv is what a
    benchmark should report: CFR converges only in the limit, so always check
    the residual rather than trusting the output.
    """
    if iterations <= 0:
        raise GameError("iterations must be positive")
    if game.players != 2:
        raise GameError("this solver handles two-player games only")
    if not game.is_zero_sum():
        raise GameError("this solver assumes a zero-sum game: some terminal does not sum to 0")
    regrets: dict[str, list[float]] = {i: [0.0] * len(a) for i, (_, a) in game.infosets.items()}
    totals: dict[str, list[float]] = {i: [0.0] * len(a) for i, (_, a) in game.infosets.items()}

    def current(values: Sequence[float]) -> tuple[float, ...]:
        positive = [max(r, 0.0) for r in values]
        total = sum(positive)
        n = len(positive)
        return tuple(p / total for p in positive) if total > 0 else tuple(1.0 / n for _ in range(n))

    def walk(node: Node, sigma: Mapping[str, Sequence[float]], reach0: float, reach1: float, t: int) -> float:
        if isinstance(node, Terminal):
            return float(node.utilities[0])
        if isinstance(node, Chance):
            # Chance is part of both players' reach: \u03c0_{-i} and the averaging
            # weight both count the probability of the branch.
            return _sum(
                (p, walk(c, sigma, reach0 * p, reach1 * p, t))
                for p, c in zip(node.probabilities, node.children)
            )
        infoset = node.infoset
        weights = sigma[infoset]
        player = node.player
        values = [
            walk(
                child,
                sigma,
                reach0 * weights[a] if player == 0 else reach0,
                reach1 * weights[a] if player == 1 else reach1,
                t,
            )
            for a, child in enumerate(node.children)
        ]
        node_value = sum(weights[a] * values[a] for a in range(len(weights)))
        sign = 1.0 if player == 0 else -1.0
        own_reach = reach0 if player == 0 else reach1
        opp_reach = reach1 if player == 0 else reach0
        weight = t if linear_averaging else 1.0
        for a in range(len(weights)):
            regrets[infoset][a] += opp_reach * sign * (values[a] - node_value)
            totals[infoset][a] += weight * own_reach * weights[a]
        return node_value

    for t in range(1, iterations + 1):
        sigma = {infoset: current(row) for infoset, row in regrets.items()}
        walk(game.root, sigma, 1.0, 1.0, t)
    out: dict[str, tuple[float, ...]] = {}
    for infoset, row in totals.items():
        total = sum(row)
        n = len(row)
        out[infoset] = tuple(v / total for v in row) if total > 0 else tuple(1.0 / n for _ in range(n))
    return out
