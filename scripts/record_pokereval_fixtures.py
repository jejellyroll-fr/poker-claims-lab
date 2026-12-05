"""Record poker-eval solver outputs as fixtures in data/pokereval/.

    POKER_EVAL_TOOLS=~/path/to/poker-eval/build/rel/tools \
        python scripts/record_pokereval_fixtures.py ~/path/to/poker-eval

Each fixture keeps the solver's report (run summary, metrics, decision steps
and strategy table) under a header recording the exact command, the
poker-eval revision and whether its working tree had local changes. Tests
re-check the stored strategies exactly, so CI never needs poker-eval itself.
"""

from __future__ import annotations

import datetime
import re
import subprocess
import sys
from pathlib import Path

from poker_claims_lab.backends import pokereval_solver as S
from poker_claims_lab.benchmarks import POLAR_RIVER

OUT = Path(__file__).resolve().parents[1] / "data" / "pokereval"
# Run summary, metrics, decision steps and the strategy table; nothing else.
KEEP = re.compile(r"^(iterations=|guarantee=|tree_step |step node=|STRATEGY REPORT|[2-9TJQKA][cdhs][2-9TJQKA][cdhs]\t)")
RUNS = [(2_000, 1), (20_000, 1), (200_000, 1), (2_000, 2), (20_000, 2), (200_000, 2)]
# The solver's default (sampled) measurement, then the exact one (poker-eval #579,
# needs --br-mode). Same seeds, so both files hold the same strategies.
MODES = [(None, ""), ("exact", "_exact")]


def revision(repo: Path) -> str:
    sha = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    # Submodules are ignored: poker-eval's only one is the Unity test framework,
    # which never enters pe-preflop-solve.
    dirty = subprocess.run(["git", "-C", str(repo), "status", "--porcelain", "--ignore-submodules=all"],
                           capture_output=True, text=True).stdout.strip()
    return f"{sha}{' (working tree has uncommitted changes)' if dirty else ''}"


def main(repo: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    game = POLAR_RIVER()
    rev = revision(Path(repo).expanduser())
    today = datetime.date.today().isoformat()
    for (iterations, seed), (br_mode, suffix) in [(run, mode) for mode in MODES for run in RUNS]:
        _, raw = S.solve(game, iterations, seed, br_mode=br_mode)
        kept = [line for line in raw.splitlines() if KEEP.match(line)]
        cmd = " ".join(S.command(game, Path("river.tree.json"), iterations, seed, Path("pe-preflop-solve"), br_mode=br_mode))
        header = [
            "# poker-eval pe-preflop-solve output, recorded by scripts/record_pokereval_fixtures.py",
            f"# date: {today}",
            f"# poker-eval revision: {rev}",
            f"# command: {cmd}",
            "# tree: poker_claims_lab.backends.pokereval_solver.river_tree(bet)",
        ]
        path = OUT / f"polar_river_it{iterations}_seed{seed}{suffix}.txt"
        path.write_text("\n".join(header + kept) + "\n", encoding="utf-8")
        print(path.name)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
