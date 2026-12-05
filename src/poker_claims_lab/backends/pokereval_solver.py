"""Run poker-eval's sampled CFR solver (``pe-preflop-solve``) on a river subgame.

poker-eval is GPL-3.0-or-later and is never bundled: this module only runs its
command-line solver as a separate program, found through the
``POKER_EVAL_TOOLS`` environment variable (the folder holding
``pe-preflop-solve``) or the ``tools_dir`` argument.

The solver prints average strategies as a text table with one decimal
(``check=96.2%,bet=3.8%``), so strategies read back carry a rounding error of
up to 0.05 percentage point per action. :func:`parse_report` renormalises each
row.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from ..subgame import Combo, RiverGame, combo, combo_text

# In the tree, seat 1 (P2 in the report) bets first and seat 0 (P1) responds.
BETTOR_SEAT, CALLER_SEAT = 1, 0


def find_solver(tools_dir: str | Path | None = None) -> Path | None:
    folder = tools_dir or os.environ.get("POKER_EVAL_TOOLS")
    if not folder:
        return None
    path = Path(folder).expanduser() / "pe-preflop-solve"
    return path if path.is_file() and os.access(path, os.X_OK) else None


def river_tree(bet: float) -> dict:
    """Check/bet then fold/call, with an absolute bet size.

    The size is absolute (``pot_sizing: false``) so the bet the solver plays
    is exactly ``game.bet``; ``parse_report`` reads it back as ``to_call``.
    """
    return {
        "version": 1,
        "root": "bettor",
        "betProfiles": [{"id": "fixed", "sizes": [bet], "pot_sizing": False}],
        "nodes": [
            {"id": "bettor", "type": "player", "street": "RIVER", "player": BETTOR_SEAT, "bet_profile": "fixed",
             "actions": [{"type": "call", "next": "showdown"}, {"type": "raise", "size_index": 0, "next": "caller"}]},
            {"id": "caller", "type": "player", "street": "RIVER", "player": CALLER_SEAT, "bet_profile": "fixed",
             "actions": [{"type": "fold", "next": "bettor_wins"}, {"type": "call", "next": "showdown"}]},
            {"id": "bettor_wins", "type": "terminal", "street": "RIVER"},
            {"id": "showdown", "type": "terminal", "street": "RIVER"},
        ],
    }


def command(game: RiverGame, tree_path: Path, iterations: int, seed: int, solver: Path, br_samples: int = 64,
            br_mode: str | None = None) -> list[str]:
    """``br_mode`` ("sampled", "exact" or "auto") is passed as ``--br-mode``; None leaves the solver default.

    ``exact`` needs a poker-eval build that has ``--br-mode`` (poker-eval issue #579).
    """
    if any(w != 1.0 for _, w in game.bettor_range + game.caller_range):
        raise ValueError("this backend passes ranges as plain combo lists: weights must all be 1")
    if br_mode not in (None, "sampled", "exact", "auto"):
        raise ValueError(f"unknown br_mode: {br_mode}")
    mode = ["--br-mode", br_mode] if br_mode else []
    return [str(solver)] + mode + [
        "--game", "holdem", "--players", "2", "--samples", "1",
        "--br-samples", str(br_samples), "--algorithm", "external-mccfr", "--backend", "cpu_ref",
        "--precision", "f64", "--threads", "1", "--seed", str(seed), "--target-mbb", "0",
        "--tree", str(tree_path), "--street", "river", "--board", "".join(game.board),
        "--pot", f"{game.pot:g}", "--iterations", str(iterations),
        f"--range{BETTOR_SEAT}", ",".join(combo_text(c) for c, _ in game.bettor_range),
        f"--range{CALLER_SEAT}", ",".join(combo_text(c) for c, _ in game.caller_range),
    ]


@dataclass
class SolverReport:
    bet_probs: dict[Combo, float]
    call_probs: dict[Combo, float]
    # As printed by the solver, chips per game. In this heads-up game poker-eval's
    # exploitability_raw is the NashConv: the SUM of both best-response gains,
    # twice RiverGame.exploitability (their average).
    reported_exploitability: float | None
    reported_nash_conv: float | None
    br_mode: str | None  # "sampled" (clairvoyant upper bound, poker-eval #579) or "exact"
    iterations: int | None
    to_call: float | None  # bet size the solver actually used, read from its report


_ROW = re.compile(r"^([2-9TJQKA][cdhs][2-9TJQKA][cdhs])\t(\d+)\tP\d\t([^\t]+)\t")
_FREQ = re.compile(r"([a-z]+)=([0-9.]+)%")


def parse_report(text: str) -> SolverReport:
    bet, call = {}, {}
    for line in text.splitlines():
        m = _ROW.match(line)
        if not m:
            continue
        hand, node, freqs = m.group(1), int(m.group(2)), dict((k, float(v)) for k, v in _FREQ.findall(m.group(3)))
        if node == 0:
            total = freqs.get("check", 0) + freqs.get("bet", 0)
            bet[combo(hand)] = freqs.get("bet", 0) / total
        elif node == 1:
            total = freqs.get("fold", 0) + freqs.get("call", 0)
            call[combo(hand)] = freqs.get("call", 0) / total

    def number(pattern):
        m = re.search(pattern, text, flags=re.M)
        return float(m.group(1)) if m else None

    iterations = number(r"^iterations=(\d+)")
    return SolverReport(
        bet_probs=bet,
        call_probs=call,
        reported_exploitability=number(r"exploitability_raw=([0-9.]+)"),
        reported_nash_conv=number(r"nash_conv_raw=([0-9.]+)"),
        br_mode=(lambda m: m.group(1) if m else None)(re.search(r"\bbr_mode=([a-z]+)", text)),
        iterations=int(iterations) if iterations is not None else None,
        to_call=number(r"step node=1 .*?to_call=([0-9.]+)"),
    )


def strategies_for(game: RiverGame, report: SolverReport) -> tuple[list[float], list[float]]:
    """Order a report's strategies like the game's ranges. Missing combos raise KeyError."""
    return ([report.bet_probs[c] for c, _ in game.bettor_range], [report.call_probs[c] for c, _ in game.caller_range])


def solve(game: RiverGame, iterations: int = 20000, seed: int = 1, tools_dir: str | Path | None = None,
          br_mode: str | None = None) -> tuple[SolverReport, str]:
    """Run the solver; return the parsed report and the raw text it printed."""
    solver = find_solver(tools_dir)
    if solver is None:
        raise FileNotFoundError("pe-preflop-solve not found: set POKER_EVAL_TOOLS to poker-eval's build/<preset>/tools")
    with tempfile.TemporaryDirectory() as tmp:
        tree = Path(tmp) / "river.tree.json"
        tree.write_text(json.dumps(river_tree(game.bet)), encoding="utf-8")
        result = subprocess.run(command(game, tree, iterations, seed, solver, br_mode=br_mode), capture_output=True, text=True, timeout=600)
    if result.returncode != 0:
        raise RuntimeError(f"pe-preflop-solve failed ({result.returncode}): {result.stderr[-500:]}")
    return parse_report(result.stdout), result.stdout
