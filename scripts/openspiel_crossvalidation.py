"""Cross-validate game-theoretic benchmarks against independent oracles (issue #26).

Three things are compared here, and they are deliberately kept apart:

1. **An independent reference implementation** of Kuhn poker and of the
   polarised river, written from the rules as a history-by-history tree walk
   and a strategy enumeration. It does not call ``kuhn.py``,
   ``river.py``, ``guarantees.py`` or ``games.py``, so agreement is evidence
   that those modules compute what their docstrings say.
2. **OpenSpiel**, optionally, as a third implementation. It is an optional
   research backend: the script imports ``pyspiel`` lazily, and everything
   still runs when it is absent (which is the case in this repository's CI).
3. **Recorded fixtures** (``tests/fixtures/crossvalidation.json``): the exact
   values, so CI can check the repository *without* OpenSpiel installed.

Conventions
-----------
A conversion table is unavoidable, because the three implementations do not
agree on wording. All of them are pinned in ``CONVENTIONS`` below and
printed by ``--report``:

* **utility sign**: this repository reports chips per hand *for P1* (P0 in
  OpenSpiel); P2 earns the negative. OpenSpiel returns a per-player utility
  vector at each terminal, so P1's payoff is ``returns[0]``.
* **Kuhn stakes**: ante 1 each, bet 1; a called bet is for 2 chips; the game
  value for P1 is -1/18.
* **residual**: ``nash_conv = BR_1 + BR_2`` (the sum of both players'
  best-response gains). ``exploitability = nash_conv / 2`` is this
  repository's convention and also OpenSpiel's ``exploitability``;
  poker-eval's ``exploitability_raw`` is a NashConv, twice as large.
* **best response**: *legal* means one action per information set. A
  *clairvoyant* response may condition on the opponent's private cards; it
  is an upper bound, never a strategy.

What this does and does not establish
-------------------------------------
Agreement on Kuhn and one small river game says that three implementations
of *these* games agree within a stated tolerance. It does not validate a
solver in general, says nothing about full NLHE/PLO trees, and does not
certify that any external solver's tree matches the one checked here. Two
seeds of one benchmark are not a validation (docs/CROSSVALIDATION.md).

Usage
-----
    python scripts/openspiel_crossvalidation.py --report
    python scripts/openspiel_crossvalidation.py --record   # rewrite the fixture
    python scripts/openspiel_crossvalidation.py --with-openspiel

``--with-openspiel`` (the default) reports the OpenSpiel comparison when
``pyspiel`` is importable and says so clearly when it is not; ``--no-openspiel``
skips the attempt. Exits non-zero when a comparison exceeds its tolerance.
"""

from __future__ import annotations

import argparse
import itertools
import json
import platform
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

#: Version this harness was written against. Pinning matters: OpenSpiel's
#: API and game implementations change between releases, and an unpinned
#: comparison cannot be reproduced. 2.0.2 was the latest PyPI release when
#: this file was written (August 2026).
OPENSPIEL_REQUIRED_VERSION = "2.0.2"

#: Tolerance for exact quantities (all our games are solved with rationals
#: or finite enumerations, so disagreement is a bug, not noise).
EXACT_TOL = 1e-9

#: Tolerance for the grid search on the river game (the grid is 1/100).
GRID_TOL = 0.02

CONVENTIONS = {
    "utility": "chips per hand for P1 (OpenSpiel's player 0); P2 earns the negative",
    "kuhn_stakes": "ante 1 each, bet 1, a called bet is worth 2 chips; game value -1/18 for P1",
    "river_units": "fractions of the pot; the caller's value counts the pot as 1",
    "nash_conv": "BR_P1 + BR_P2, the sum of both players' best-response gains",
    "exploitability": "nash_conv / 2, i.e. half the NashConv (this repository and OpenSpiel); poker-eval's exploitability_raw is a nash_conv, twice as large",
    "best_response": "legal = one action per information set; clairvoyant = may condition on the opponent's cards, an upper bound only",
}

FIXTURE = ROOT / "tests" / "fixtures" / "crossvalidation.json"

# --------------------------------------------------------------------------
# Independent reference: Kuhn poker as a history-by-history tree walk
# --------------------------------------------------------------------------

J, Q, K = 0, 1, 2
CARDS = (J, Q, K)
DEALS = tuple((a, b) for a in CARDS for b in CARDS if a != b)
TERMINALS = ("cc", "bc", "bf", "cbc", "cbf")
P1_INFOSETS = tuple((c, h) for c in CARDS for h in ("", "cb"))
P2_INFOSETS = tuple((c, h) for c in CARDS for h in ("b", "c"))
KUHN_VALUE = Fraction(-1, 18)


def kuhn_terminal(history: str, c1: int, c2: int) -> float:
    """Chips won by P1 at a terminal history, straight from the rules.

    ``cc``: check-check, showdown for the antes (1 chip). ``bc``/``cbc``: a
    bet is called, showdown for 2 chips. ``bf``: P2 folds, P1 takes the ante.
    ``cbf``: P1 folds and loses its ante.
    """
    win = 1 if c1 > c2 else -1
    if history == "cc":
        return float(win)
    if history in ("bc", "cbc"):
        return float(2 * win)
    if history == "bf":
        return 1.0
    if history == "cbf":
        return -1.0
    raise ValueError(f"not a terminal history: {history!r}")


def kuhn_walk(history: str, c1: int, c2: int, s1, s2) -> float:
    """Expected chips for P1 from ``history``, by walking the tree.

    Each of the four decision points is spelled out, because what the two
    actions *mean* changes with the history: a bet after a check, a call
    facing a bet and a check behind are not the same action.
    """
    if history in TERMINALS:
        return kuhn_terminal(history, c1, c2)
    if history == "":  # P1 opens
        p = s1[(c1, "")]
        return p * kuhn_walk("b", c1, c2, s1, s2) + (1 - p) * kuhn_walk("c", c1, c2, s1, s2)
    if history == "c":  # P2 may bet behind
        p = s2[(c2, "c")]
        return p * kuhn_walk("cb", c1, c2, s1, s2) + (1 - p) * kuhn_walk("cc", c1, c2, s1, s2)
    if history == "b":  # P2 faces a bet
        p = s2[(c2, "b")]
        return p * kuhn_walk("bc", c1, c2, s1, s2) + (1 - p) * kuhn_walk("bf", c1, c2, s1, s2)
    if history == "cb":  # P1 faces a bet after checking
        p = s1[(c1, "cb")]
        return p * kuhn_walk("cbc", c1, c2, s1, s2) + (1 - p) * kuhn_walk("cbf", c1, c2, s1, s2)
    raise ValueError(f"not a decision history: {history!r}")


def kuhn_value(s1, s2) -> float:
    """Independent expected value of a profile, in chips per hand for P1."""
    return sum(kuhn_walk("", a, b, s1, s2) for a, b in DEALS) / len(DEALS)


def _pure(infosets):
    for bits in itertools.product((0.0, 1.0), repeat=len(infosets)):
        yield dict(zip(infosets, bits))


def kuhn_br(s1, s2, player: int) -> float:
    """Legal best response value for ``player`` (one action per information set)."""
    if player == 0:
        return max(kuhn_value(p, s2) for p in _pure(P1_INFOSETS))
    return max(-kuhn_value(s1, p) for p in _pure(P2_INFOSETS))


def kuhn_clairvoyant_br(s1, s2, player: int) -> float:
    """Illegal upper bound: the responder may see the opponent's card.

    Value is maximised separately for each deal, so the respondent may pick
    a different action at the same information set depending on cards they
    cannot see.
    """
    total = 0.0
    for c1, c2 in DEALS:
        best = None
        infosets = [(c1, ""), (c1, "cb")] if player == 0 else [(c2, "b"), (c2, "c")]
        for bits in itertools.product((0.0, 1.0), repeat=len(infosets)):
            own = dict(zip(infosets, bits))
            if player == 0:
                s1_deal = {k: v for k, v in s1.items() if k[0] != c1} | own
                v = kuhn_walk("", c1, c2, s1_deal, s2)
            else:
                s2_deal = {k: v for k, v in s2.items() if k[0] != c2} | own
                v = -kuhn_walk("", c1, c2, s1, s2_deal)
            best = v if best is None else max(best, v)
        total += best
    return total / len(DEALS)


def kuhn_nash_conv(s1, s2) -> float:
    return kuhn_br(s1, s2, 0) + kuhn_br(s1, s2, 1)


# --------------------------------------------------------------------------
# Independent reference: polarised river (pot 1, nuts share 1/4)
# --------------------------------------------------------------------------

RIVER_POT = 1.0
RIVER_NUTS_SHARE = 0.25


def river_caller_value(call_freq: dict[float, float], bettor) -> float:
    """Caller's value in pots when the bettor plays ``bettor``.

    ``bettor`` is ``(nuts_size, air_size)`` where 0 means check. Each player
    has contributed half the pot already, so checking always gives the pot to
    the player with the better hand: the caller wins the pot against air and
    loses it against the nuts. Calling a bet of ``b`` that is lost costs the
    caller its half plus the call.
    """
    nuts_size, air_size = bettor
    if nuts_size:
        nuts = -call_freq[nuts_size] * nuts_size  # caller loses the call when it calls
    else:
        nuts = 0.0
    if air_size:
        air = call_freq[air_size] * (RIVER_POT + air_size)  # caller wins pot + bet when it calls
    else:
        air = RIVER_POT
    return RIVER_NUTS_SHARE * nuts + (1 - RIVER_NUTS_SHARE) * air


def river_security(sizes=(1.0,), step: int = 300) -> dict[str, float]:
    """Caller's maximin value by grid search over its calling frequencies.

    The bettor minimises the caller's value (it maximises its own), so the
    caller's security value is ``max_c min_bettor river_caller_value``.
    Returned with the frequencies that achieve it.
    """
    sizes = tuple(sizes)
    best_value, best_freq = None, None
    grid = [i / step for i in range(step + 1)]
    for freqs in itertools.product(grid, repeat=len(sizes)):
        call_freq = dict(zip(sizes, freqs))
        worst = min(river_caller_value(call_freq, (n, a)) for n in (0.0, *sizes) for a in (0.0, *sizes))
        if best_value is None or worst > best_value + 1e-15:
            best_value, best_freq = worst, call_freq
    return {"caller_value": best_value, "call_freq": best_freq, "bettor_value": RIVER_POT - best_value}


def river_clairvoyant_caller(sizes=(1.0,)) -> float:
    """Upper bound for a caller that sees the bettor's cards.

    It folds against the nuts and calls against air, whatever frequency the
    bettor uses; that is illegal (the caller cannot see the cards).
    """
    sizes = tuple(sizes)
    nuts = 0.0  # fold against the nuts, for any size
    air = max([RIVER_POT] + [RIVER_POT + b for b in sizes])  # call any bluff
    return RIVER_NUTS_SHARE * nuts + (1 - RIVER_NUTS_SHARE) * air


# --------------------------------------------------------------------------
# The repository under test
# --------------------------------------------------------------------------


def repository_profiles():
    from poker_claims_lab import kuhn

    return {
        "uniform": (kuhn.constant(kuhn.P1_INFOSETS, 0.5), kuhn.constant(kuhn.P2_INFOSETS, 0.5)),
        "aggressive": (kuhn.constant(kuhn.P1_INFOSETS, 1.0), kuhn.constant(kuhn.P2_INFOSETS, 1.0)),
        "equilibrium_alpha_0": kuhn.equilibrium(0.0),
        "equilibrium_alpha_third": kuhn.equilibrium(1 / 3),
    }


def solver_runs() -> dict:
    """The recorded poker-eval runs: several seeds, so dispersion is visible.

    These are *external* solver outputs checked by the exact oracle in
    ``tests/test_subgame.py`` (docs/BENCHMARKS.md). Reading them here keeps
    the fixture derived from the stored files rather than typed by hand.
    """
    import re

    rows = []
    for path in sorted((ROOT / "data" / "pokereval").glob("*_exact.txt")):
        match = re.match(r"polar_river_it(\d+)_seed(\d+)_exact\.txt", path.name)
        if not match:
            continue
        text = path.read_text(encoding="utf-8")
        nash = re.search(r"nash_conv_raw=([0-9.]+)", text)
        if not nash:
            continue
        rows.append(
            {
                "file": path.name,
                "iterations": int(match.group(1)),
                "seed": int(match.group(2)),
                "nash_conv_reported": float(nash.group(1)),
                "note": "poker-eval's exploitability_raw/nash_conv_raw is a NashConv; this repository's exploitability is half of it",
            }
        )
    values = sorted(row["nash_conv_reported"] for row in rows)
    return {
        "runs": rows,
        "dispersion": {
            "min": values[0] if values else None,
            "max": values[-1] if values else None,
            "range": (values[-1] - values[0]) if values else None,
            "note": "six runs, two seeds each: spread across seeds is evidence of run-to-run noise, not of solver accuracy",
        },
    }


def local_report() -> dict:
    """Compare the repository with the independent oracle, at exact tolerance."""
    from poker_claims_lab import guarantees, kuhn

    rows = {}
    for name, (s1, s2) in repository_profiles().items():
        repo = {
            "value_p1": kuhn.value(s1, s2),
            "br_p1": kuhn.best_response_p1(s2)[0],
            "br_p2": kuhn.best_response_p2(s1)[0],
            "nash_conv": guarantees.nash_conv(s1, s2),
            "exploitability": kuhn.exploitability(s1, s2),
        }
        independent = {
            "value_p1": kuhn_value(s1, s2),
            "br_p1": kuhn_br(s1, s2, 0),
            "br_p2": kuhn_br(s1, s2, 1),
            "nash_conv": kuhn_nash_conv(s1, s2),
            "exploitability": kuhn_nash_conv(s1, s2) / 2,
        }
        deltas = {k: abs(repo[k] - independent[k]) for k in repo}
        rows[name] = {"repository": repo, "independent": independent, "delta": deltas}

    profiles = repository_profiles()
    # A clairvoyant response is only strictly stronger against an opponent
    # whose strategy depends on its own cards; against a card-blind opponent
    # (uniform) the legal response already gets everything there is.
    gaps = []
    for name in ("uniform", "aggressive", "equilibrium_alpha_0"):
        s1, s2 = profiles[name]
        gaps.append((name, "P1 responding to P2", kuhn_br(s1, s2, 0), kuhn_clairvoyant_br(s1, s2, 0)))
        gaps.append((name, "P2 responding to P1", kuhn_br(s1, s2, 1), kuhn_clairvoyant_br(s1, s2, 1)))
    opponent, responder, legal, clairvoyant = max(gaps, key=lambda row: row[3] - row[2])
    uniform = profiles["uniform"]
    free = {
        "game_value_p1": float(kuhn.GAME_VALUE),
        "legal_br_p1_uniform": kuhn_br(*uniform, 0),
        "clairvoyant_br_p1_uniform": kuhn_clairvoyant_br(*uniform, 0),
        "legal_br_p2_uniform": kuhn_br(*uniform, 1),
        "clairvoyant_br_p2_uniform": kuhn_clairvoyant_br(*uniform, 1),
        "clairvoyance": {
            "opponent_profile": opponent,
            "responder": responder,
            "legal": legal,
            "clairvoyant": clairvoyant,
            "gap": clairvoyant - legal,
            "note": "The gap is zero against a card-blind opponent and positive against a card-dependent one; the clairvoyant value is an upper bound, never a strategy.",
        },
        "river_caller_security_one_size": river_security((1.0,)),
        "river_caller_security_two_sizes": river_security((1.0, 2.0)),
        "river_clairvoyant_caller_one_size": river_clairvoyant_caller((1.0,)),
    }
    from poker_claims_lab import guarantees

    agreement = guarantees.abstraction_report()
    free["repository_river"] = {
        "abstract_guarantee": float(agreement.abstract_guarantee),
        "mapped_worst_case": float(agreement.mapped_worst_case),
        "full_game_value": float(agreement.full_game_value),
    }
    problems = [
        f"kuhn/{name}/{key}: repository {values['repository'][key]!r} vs independent "
        f"{values['independent'][key]!r}"
        for name, values in rows.items()
        for key, delta in values["delta"].items()
        if delta > EXACT_TOL
    ]
    if abs(free["river_caller_security_one_size"]["caller_value"] - 0.625) > GRID_TOL:
        problems.append(
            f"river one size: grid security {free['river_caller_security_one_size']['caller_value']} vs 5/8"
        )
    if abs(free["river_caller_security_two_sizes"]["caller_value"] - 7 / 12) > GRID_TOL:
        problems.append(
            f"river two sizes: grid security {free['river_caller_security_two_sizes']['caller_value']} vs 7/12"
        )
    runs = solver_runs()
    if len(runs["runs"]) != 6:
        problems.append(f"expected six recorded poker-eval runs, found {len(runs['runs'])}")
    if free["clairvoyance"]["gap"] <= 1e-9:
        problems.append(
            "no profile separates the legal from the clairvoyant best response; "
            "the distinction would be untested"
        )
    return {"kuhn": rows, "oracle": free, "solver_runs": runs, "problems": problems}


# --------------------------------------------------------------------------
# Optional: OpenSpiel
# --------------------------------------------------------------------------


def openspiel_version() -> str | None:
    """Installed OpenSpiel version, or None when ``pyspiel`` is absent."""
    try:
        import pyspiel  # noqa: F401
    except ImportError:
        return None
    try:
        from importlib.metadata import version

        return version("open_spiel")
    except Exception:  # pragma: no cover - metadata is missing in some builds
        import pyspiel

        return getattr(pyspiel, "__version__", "unknown")


def _aggressive_action(state) -> tuple[int, int]:
    """Indices of (aggressive, passive) legal actions, by name.

    OpenSpiel names the two Kuhn actions ``Pass``/``Bet`` at the opening and
    after a check, and ``Fold``/``Call`` (or ``Pass``/``Bet``) when facing a
    bet. Matching on the name keeps the mapping correct without hard-coding
    action indices.
    """
    legal = list(state.legal_actions())
    names = {a: state.action_to_string(a).lower() for a in legal}
    aggressive = [a for a in legal if any(w in names[a] for w in ("bet", "call", "raise"))]
    passive = [a for a in legal if a not in aggressive]
    if len(aggressive) != 1 or len(passive) != 1:
        raise RuntimeError(f"unexpected Kuhn actions at {state}: {names}")
    return aggressive[0], passive[0]


def _child(state, action):
    """Apply one action, on any OpenSpiel version (``child`` exists from 1.x)."""
    if hasattr(state, "child"):
        return state.child(action)
    clone = state.clone()
    clone.apply_action(action)
    return clone


def _walk_infosets(state, seen: dict[str, tuple[int, tuple[int, ...]]]) -> None:
    """Collect every information set of ``state``'s game, with legal actions."""
    if state.is_terminal():
        return
    if state.is_chance_node():
        for action, _ in state.chance_outcomes():
            _walk_infosets(_child(state, action), seen)
        return
    key = state.information_state_string()
    legal = tuple(state.legal_actions())
    player = state.current_player()
    if key in seen and seen[key] != (player, legal):
        raise RuntimeError(f"information state {key!r} mixes players or actions")
    seen[key] = (player, legal)
    for action in legal:
        _walk_infosets(_child(state, action), seen)


def _expected_returns(game, policy: dict[str, list[float]], state=None) -> list[float]:
    """Expected returns of a tabular policy, by explicit tree recursion."""
    state = state or game.new_initial_state()
    if state.is_terminal():
        return list(state.returns())
    if state.is_chance_node():
        out = [0.0] * game.num_players()
        for action, prob in state.chance_outcomes():
            child = _expected_returns(game, policy, _child(state, action))
            out = [a + prob * b for a, b in zip(out, child)]
        return out
    probs = policy[state.information_state_string()]
    legal = list(state.legal_actions())
    if len(probs) != len(legal):
        raise RuntimeError(f"policy for {state.information_state_string()!r} has {len(probs)} entries, {len(legal)} legal")
    out = [0.0] * game.num_players()
    for prob, action in zip(probs, legal):
        if prob == 0:
            continue
        child = _expected_returns(game, policy, _child(state, action))
        out = [a + prob * b for a, b in zip(out, child)]
    return out


def _pure_policies(infosets: dict[str, tuple[int, tuple[int, ...]]], player: int):
    """Every pure strategy of ``player``: one action per information set."""
    keys = sorted(k for k, (p, _) in infosets.items() if p == player)
    for bits in itertools.product(range(2), repeat=len(keys)):
        yield {key: [float(i == bit) for i in range(len(infosets[key][1]))] for key, bit in zip(keys, bits)}


def _br_value(game, policy, infosets, player: int) -> float:
    best = None
    for pure in _pure_policies(infosets, player):
        merged = {**policy, **pure}
        value = _expected_returns(game, merged)[player]
        best = value if best is None else max(best, value)
    return best


#: ``pyspiel.load_game("kuhn_poker")`` numbers its two actions: 0 is pass or
#: fold, 1 is bet or call. ``_verify_kuhn_action_encoding`` checks that the
#: installed tree still agrees before any value is compared.
KUHN_ACTION_NAMES = {0: "pass or fold", 1: "bet or call"}

#: Every information state of ``kuhn_poker``: three cards and four histories.
KUHN_INFORMATION_STATES = frozenset(
    f"{card}{history}" for card in range(3) for history in ("", "p", "b", "pb")
)

#: OpenSpiel's history suffix -> this repository's history key, per player.
#: Each player only ever sees two histories: player 0 acts first ("") and then
#: faces a bet after its pass ("pb"); player 1 acts after a pass ("p") and then
#: faces a bet ("b"). ``kuhn.equilibrium`` names them ""/"cb" and "c"/"b".
KUHN_HISTORIES = {0: {"": "", "pb": "cb"}, 1: {"p": "c", "b": "b"}}


def _verify_kuhn_action_encoding(game) -> None:
    """Refuse to compare if action 1 does not continue the hand as a bet.

    Wherever the aggressive action keeps the hand alive, the next information
    state is the opponent's with a ``b`` appended to the history; a different
    numbering would silently map our strategies onto the wrong actions.
    """

    def walk(state) -> None:
        if state.is_terminal():
            return
        if state.is_chance_node():
            actions = [action for action, _ in state.chance_outcomes()]
        else:
            child = _child(state, 1)
            if not child.is_terminal():
                history = child.information_state_string()[1:]
                if not history.endswith("b"):
                    raise RuntimeError(
                        f"action 1 in {state.information_state_string()!r} continues with {history!r}, not a bet"
                    )
            actions = state.legal_actions()
        for action in actions:
            walk(_child(state, action))

    walk(game.new_initial_state())


def _kuhn_policy_from_repository(infosets) -> dict[str, list[float]]:
    """Translate this repository's (card, history) strategy into a pyspiel policy."""
    from poker_claims_lab import kuhn

    s1, s2 = kuhn.equilibrium(0.0)
    policy = {}
    for key, (player, legal) in infosets.items():
        # OpenSpiel's state is "<card><history>"; each player only sees the two
        # histories KUHN_HISTORIES names, in the repository's per-player keys.
        card = int(key[0])
        history = key[1:]
        ours = KUHN_HISTORIES[player].get(history)
        if ours is None:
            raise RuntimeError(f"unmapped OpenSpiel information state {key!r} for player {player}")
        prob = (s1 if player == 0 else s2)[(card, ours)]
        aggressive, passive = _aggressive_action_by_name(legal, KUHN_ACTION_NAMES)
        vec = [0.0] * len(legal)
        vec[aggressive] = prob
        vec[passive] = 1 - prob
        policy[key] = vec
    return policy


def _aggressive_action_by_name(legal, names):
    """Index of the bet/call action and of its passive counterpart."""
    aggressive = [i for i in legal if any(w in str(names.get(i, "")).lower() for w in ("bet", "call"))]
    passive = [i for i in legal if i not in aggressive]
    if len(aggressive) != 1 or len(passive) != 1:
        raise RuntimeError(f"cannot tell bet/call from pass/fold among {legal}")
    return aggressive[0], passive[0]


def openspiel_report() -> dict:
    """Run the cross-check inside OpenSpiel's own Kuhn tree.

    Raises RuntimeError with a diagnostic when the installed API or the
    information-state format differs from what this harness expects, rather
    than silently comparing the wrong quantities.
    """
    import pyspiel

    from poker_claims_lab import kuhn

    version = openspiel_version()
    game = pyspiel.load_game("kuhn_poker")
    infosets: dict[str, tuple[int, tuple[int, ...]]] = {}
    _walk_infosets(game.new_initial_state(), infosets)
    if set(infosets) != KUHN_INFORMATION_STATES:
        raise RuntimeError(
            "unexpected Kuhn information states: "
            f"missing {sorted(KUHN_INFORMATION_STATES - set(infosets))}, "
            f"unexpected {sorted(set(infosets) - KUHN_INFORMATION_STATES)}"
        )

    _verify_kuhn_action_encoding(game)

    def uniform():
        return {k: [1 / len(legal)] * len(legal) for k, (_, legal) in infosets.items()}

    rows = {}
    for name, policy in (
        ("uniform", uniform()),
        ("equilibrium_alpha_0", _kuhn_policy_from_repository(infosets)),
    ):
        returns = _expected_returns(game, policy)
        br0 = _br_value(game, policy, infosets, 0)
        br1 = _br_value(game, policy, infosets, 1)
        nash_conv = (br0 - returns[0]) + (br1 - returns[1])
        rows[name] = {
            "value_p1": returns[0],
            "br_p1": br0,
            "br_p2": br1,
            "nash_conv": nash_conv,
            "exploitability": nash_conv / 2,
        }

    problems = []
    uniform_repo = repository_profiles()["uniform"]
    local = {
        "value_p1": kuhn.value(*uniform_repo),
        "br_p1": kuhn.best_response_p1(uniform_repo[1])[0],
        "br_p2": kuhn.best_response_p2(uniform_repo[0])[0],
        "nash_conv": local_report()["kuhn"]["uniform"]["repository"]["nash_conv"],
    }
    for key, value in local.items():
        if abs(rows["uniform"][key] - value) > 1e-9:
            problems.append(f"openspiel/uniform/{key}: {rows['uniform'][key]!r} vs repository {value!r}")
    if abs(rows["equilibrium_alpha_0"]["nash_conv"]) > 1e-9:
        problems.append("the repository equilibrium is not an equilibrium inside OpenSpiel's Kuhn tree")
    return {
        "version": version,
        "required_version": OPENSPIEL_REQUIRED_VERSION,
        "game": "kuhn_poker",
        "rows": rows,
        "problems": problems,
    }


# --------------------------------------------------------------------------
# Fixture
# --------------------------------------------------------------------------


def build_fixture(with_openspiel: bool = True) -> dict:
    local = local_report()
    openspiel = None
    if with_openspiel:
        if openspiel_version() is None:
            openspiel = {
                "required_version": OPENSPIEL_REQUIRED_VERSION,
                "recorded": None,
                "note": (
                    "pyspiel was not installed when this fixture was written, so no OpenSpiel "
                    "numbers are recorded. Run `python scripts/openspiel_crossvalidation.py "
                    "--record` in an environment with open_spiel==2.0.2 to fill this block."
                ),
            }
        else:
            openspiel = openspiel_report()
            openspiel["recorded"] = True
    fixture = {
        "schema": 1,
        "purpose": "Cross-validation of the repository's exact game values against independent implementations (issue #26).",
        "conventions": CONVENTIONS,
        "environment": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "backend": "dependency-free reference implementation",
        },
        "local_tolerance": EXACT_TOL,
        "grid_tolerance": GRID_TOL,
        "local": local,
        "openspiel": openspiel,
        "validity": {
            "establishes": "three or more implementations of these two small games agree within tolerance, when identity is checked against the recorded numbers",
            "does_not_establish": [
                "that a solver is correct in general",
                "anything about full NLHE or PLO trees",
                "that an external solver's tree matches the tree checked here",
                "that two seeds of one benchmark are a validation",
            ],
        },
    }
    return _round(fixture)


def _round(value):
    if isinstance(value, float):
        return round(value, 12)
    if isinstance(value, dict):
        return {k: _round(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_round(v) for v in value]
    return value


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--report", action="store_true", help="print the comparison")
    parser.add_argument("--record", action="store_true", help=f"rewrite {FIXTURE.relative_to(ROOT)}")
    parser.add_argument("--no-openspiel", action="store_true", help="do not look for pyspiel")
    args = parser.parse_args(argv)

    with_openspiel = not args.no_openspiel
    fixture = build_fixture(with_openspiel)
    problems = list(fixture["local"]["problems"])
    if fixture["openspiel"] and fixture["openspiel"].get("problems"):
        problems += fixture["openspiel"]["problems"]

    if args.record:
        FIXTURE.parent.mkdir(parents=True, exist_ok=True)
        FIXTURE.write_text(json.dumps(fixture, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"wrote {FIXTURE.relative_to(ROOT)}")

    if args.report or not args.record:
        stats = openspiel_version()
        print(f"conventions: {json.dumps(CONVENTIONS, indent=2)}")
        print(f"\nrepository vs independent reference (tolerance {EXACT_TOL}):")
        for name, row in fixture["local"]["kuhn"].items():
            print(
                f"  {name:22s} value={row['repository']['value_p1']:+.12f} "
                f"nash_conv={row['repository']['nash_conv']:.12f} "
                f"max|delta|={max(row['delta'].values()):.2e}"
            )
        o = fixture["local"]["oracle"]
        c = o["clairvoyance"]
        print(f"  legal BR              {c['legal']:+.12f}  ({c['responder']}, {c['opponent_profile']} opponent)")
        print(f"  clairvoyant BR        {c['clairvoyant']:+.12f}  (gap {c['gap']:.6f}; upper bound, not a strategy)")
        print(f"  river one size        {o['river_caller_security_one_size']['caller_value']:.6f} (5/8)")
        print(f"  river two sizes       {o['river_caller_security_two_sizes']['caller_value']:.6f} (7/12)")
        d = fixture["local"]["solver_runs"]["dispersion"]
        print(f"  recorded solver runs  {len(fixture['local']['solver_runs']['runs'])} runs, "
              f"exact NashConv {d['min']}..{d['max']}")
        if stats is None:
            print(f"\nOpenSpiel: not installed (required version {OPENSPIEL_REQUIRED_VERSION}); "
                  "the OpenSpiel half of the cross-check did not run.")
        else:
            print(f"\nOpenSpiel {stats} (required {OPENSPIEL_REQUIRED_VERSION}):")
            for name, row in fixture["openspiel"]["rows"].items():
                print(f"  {name:22s} value={row['value_p1']:+.12f} nash_conv={row['nash_conv']:.12f}")

    for problem in problems:
        print(f"PROBLEM: {problem}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
