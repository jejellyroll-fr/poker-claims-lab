"""Reproducible mutation testing for the critical formulas (issue #25).

Each mutant is a *documented, semantically meaningful* edit of one formula:
a sign flip, a normalisation dropped, a comparison inverted, a payoff taken
from the wrong place, or an information-set leak (a player reading the
other's card). The harness copies the repository to a temporary directory,
applies one mutant, runs the tests that should notice it, and reports
whether they did.

It is deliberately not part of the default ``pytest`` run: it takes about a
minute and it exists to *audit* the test suite, not to guard every commit.

    python scripts/mutation_check.py            # run every mutant
    python scripts/mutation_check.py --list     # show the catalogue
    python scripts/mutation_check.py --only ev_bet_sign

Exit status is 1 when a mutant marked ``must_kill`` survives: those are the
sign, normalisation and information-set mutations the issue asks CI to
catch. Surviving ``equivalent`` mutants are reported, not counted as
failures: they change code that no test can observe because the edit does
not change any output (or only changes a value the library never promises).
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYPROBE = "import poker_claims_lab, sys; print(poker_claims_lab.__file__)"


@dataclass(frozen=True)
class Mutant:
    id: str
    file: str          # relative to src/poker_claims_lab
    old: str
    new: str
    tests: tuple[str, ...]
    kind: str          # sign | normalisation | comparison | formula | information
    description: str
    must_kill: bool = True
    note: str = ""     # why a surviving mutant would be equivalent, if it is


MUTANTS: tuple[Mutant, ...] = (
    Mutant(
        "ev_bet_sign", "ev.py",
        "    return equity * (pot + 2 * bet) - bet",
        "    return equity * (pot + 2 * bet) + bet",
        ("tests/test_ev.py", "tests/test_oracles.py"),
        "sign", "the bettor pays the bet instead of winning it when called",
    ),
    Mutant(
        "ev_weights_normalised", "ev.py",
        "    return [(h.weight / total, h) for h in parts]",
        "    return [(h.weight, h) for h in parts]",
        ("tests/test_ev.py", "tests/test_properties.py"),
        "normalisation", "range weights no longer normalised by their sum",
    ),
    Mutant(
        "ev_value_gain", "ev.py",
        "    return ev_bet_called(equity, pot, bet) - ev_check_showdown(equity, pot)",
        "    return ev_bet_called(equity, pot, bet) + ev_check_showdown(equity, pot)",
        ("tests/test_ev.py", "tests/test_oracles.py"),
        "formula", "value-bet gain adds the check EV instead of subtracting it",
    ),
    Mutant(
        "ev_required_equity", "ev.py",
        "    return call / (pot + call)",
        "    return call / pot",
        ("tests/test_ev.py", "tests/test_oracles.py"),
        "formula", "pot odds forget the call in the final pot",
    ),
    Mutant(
        "river_bluff_fraction", "river.py",
        "    return bet / (pot + 2 * bet)",
        "    return bet / (pot + bet)",
        ("tests/test_oracles.py", "tests/test_properties.py"),
        "formula", "bluff share confused with the caller's MDF",
    ),
    Mutant(
        "river_mdf", "river.py",
        "    return pot / (pot + bet)",
        "    return bet / (pot + bet)",
        ("tests/test_oracles.py", "tests/test_properties.py"),
        "formula", "minimum defence frequency returns the folding frequency",
    ),
    Mutant(
        "kuhn_payoff_comparison", "kuhn.py",
        "    win = 1 if c1 > c2 else -1",
        "    win = 1 if c1 < c2 else -1",
        ("tests/test_kuhn.py", "tests/test_oracles.py"),
        "comparison", "the better card loses the showdown",
    ),
    Mutant(
        "kuhn_fold_sign", "kuhn.py",
        "    v_check_bet = p_call_back * 2 * win + (1 - p_call_back) * -1",
        "    v_check_bet = p_call_back * 2 * win + (1 - p_call_back) * 1",
        ("tests/test_kuhn.py", "tests/test_oracles.py"),
        "sign", "folding after a check-bet wins the ante instead of losing it",
    ),
    Mutant(
        "kuhn_information_leak", "kuhn.py",
        "    p_call = s2[(c2, \"b\")]",
        "    p_call = s2[(c1, \"b\")]",
        ("tests/test_kuhn.py", "tests/test_oracles.py"),
        "information", "P2 calls using P1's card: a clairvoyant information set",
    ),
    Mutant(
        "kuhn_exploitability_scaling", "kuhn.py",
        "    return (best_response_p1(s2)[0] + best_response_p2(s1)[0]) / 2",
        "    return (best_response_p1(s2)[0] + best_response_p2(s1)[0]) / 3",
        ("tests/test_kuhn.py", "tests/test_properties.py"),
        "normalisation", "wrong convention for the average of the two gains",
    ),
    Mutant(
        "icm_first_prize_only", "icm.py",
        "            out[i] += p * prizes[place]",
        "            out[i] += p * prizes[-1]",
        ("tests/test_oracles.py", "tests/test_properties.py"),
        "formula", "every place paid the last prize",
    ),
    Mutant(
        "icm_stack_normalisation", "icm.py",
        "            p = stacks[i] / total",
        "            p = stacks[i] / (total + 1)",
        ("tests/test_oracles.py", "tests/test_properties.py"),
        "normalisation", "first-place probabilities no longer sum to one",
    ),
    Mutant(
        "equity_tie_split", "equity.py",
        "        for i in winners:\n            shares[i] += 1 / len(winners)",
        "        shares[winners[0]] += 1",
        ("tests/test_equity.py", "tests/test_oracles.py"),
        "formula", "a split pot paid to one player only",
    ),
    Mutant(
        "equity_straight_span", "equity.py",
        "        if distinct[0] - distinct[4] == 4:",
        "        if distinct[0] - distinct[4] == 5:",
        ("tests/test_equity.py", "tests/test_oracles.py"),
        "comparison", "a straight needs six ranks instead of five",
    ),
    Mutant(
        "subgame_check_payoff", "subgame.py",
        "                pairs.append([i, j, w, share * p - p / 2, p / 2, share * (p + 2 * b) - p / 2 - b])",
        "                pairs.append([i, j, w, share * p + p / 2, p / 2, share * (p + 2 * b) - p / 2 - b])",
        ("tests/test_subgame.py", "tests/test_oracles.py"),
        "sign", "checking down wins the pot twice over",
    ),
    Mutant(
        "stats_sd_normalisation", "stats.py",
        "    return sd_bb100 * math.sqrt(hands / 100)",
        "    return sd_bb100 * (hands / 100)",
        ("tests/test_sheet_maths.py", "tests/test_properties.py"),
        "normalisation", "spread grows linearly with hands instead of like its root",
    ),
    Mutant(
        "cfr_player_sign", "cfr.py",
        "        sign, opp_reach, own_reach = (1, reach2, reach1) if p1_to_act else (-1, reach1, reach2)",
        "        sign, opp_reach, own_reach = (1, reach2, reach1) if p1_to_act else (1, reach1, reach2)",
        ("tests/test_kuhn.py", "tests/test_properties.py"),
        "sign", "P2's regrets minimised instead of maximised: no convergence",
    ),
    Mutant(
        "population_top_share", "population.py",
        "    return sum(winnings[:k]) / total",
        "    return sum(winnings[:k])",
        ("tests/test_properties.py", "tests/test_sheet_maths.py"),
        "normalisation", "a share of profits returned as an absolute amount",
    ),
    Mutant(
        "icm_risk_premium_numerator", "icm.py",
        "    needed = (base - lose) / (win - lose)",
        "    needed = (win - base) / (win - lose)",
        ("tests/test_models.py", "tests/test_sheet_maths.py"),
        "formula", "the break-even equity is measured from the win instead of the call cost",
    ),
    Mutant(
        "noninferiority_bounds_swapped", "noninferiority.py",
        "    upper, lower = degradation + t * se, degradation - t * se",
        "    upper, lower = degradation - t * se, degradation + t * se",
        ("tests/test_noninferiority.py",),
        "comparison", "the degradation's upper and lower bounds are swapped, so the margin is read from the wrong side",
    ),
    Mutant(
        "bootstrap_interval_low", "spots.py",
        "    lo = valid[int((1 - confidence) / 2 * (len(valid) - 1))]",
        "    lo = valid[int((1 + confidence) / 2 * (len(valid) - 1))]",
        ("tests/test_spots.py",),
        "formula", "the lower percentile is drawn from the upper tail, so the interval collapses to its high end",
    ),
    # --- mutants expected to be equivalent, kept to show the classification ---
    Mutant(
        "kuhn_alpha_bound", "kuhn.py",
        "    if not 0.0 <= alpha <= 1 / 3 + 1e-12:",
        "    if not 0.0 <= alpha <= 1 / 3 + 1e-11:",
        ("tests/test_kuhn.py",),
        "comparison", "slightly looser tolerance on alpha",
        must_kill=False,
        note="equivalent for every alpha the library is ever called with; the "
             "tolerance only decides floating-point edge cases",
    ),
    Mutant(
        "subgame_docstring_typo", "subgame.py",
        "    check          share * pot - pot/2",
        "    check          share * pot - pot / 2",
        ("tests/test_subgame.py",),
        "formatting", "whitespace inside the docstring's formula table",
        must_kill=False,
        note="equivalent: a docstring line, no code path",
    ),
)

IGNORE = shutil.ignore_patterns(".git", ".venv", "__pycache__", ".pytest_cache", ".freebuff", "*.egg-info")


def copy_repository(destination: Path) -> None:
    for name in ("src", "tests", "claims", "docs", "examples", "scripts", "data", "pyproject.toml", "README.md"):
        source = ROOT / name
        if source.is_dir():
            shutil.copytree(source, destination / name, ignore=IGNORE)
        else:
            shutil.copy2(source, destination / name)


def run_tests(directory: Path, tests: tuple[str, ...], timeout: int = 180) -> tuple[bool, str, float]:
    """True when the tests pass, their short output, and the duration."""
    import os

    env = dict(os.environ)
    env["PYTHONPATH"] = str(directory / "src") + os.pathsep + env.get("PYTHONPATH", "")
    env.pop("PYTHONDONTWRITEBYTECODE", None)
    start = time.perf_counter()
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider", *tests],
        cwd=directory,
        env=env,
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    elapsed = time.perf_counter() - start
    output = (proc.stdout + proc.stderr).strip().splitlines()
    return proc.returncode == 0, output[-1] if output else "", elapsed


def check_import_origin(directory: Path) -> str:
    """The mutated copy must be the package under test, not the installed one."""
    import os

    env = dict(os.environ)
    env["PYTHONPATH"] = str(directory / "src")
    proc = subprocess.run([sys.executable, "-c", PYPROBE], cwd=directory, env=env, capture_output=True, text=True)
    return proc.stdout.strip()


def apply_mutant(directory: Path, mutant: Mutant) -> tuple[bool, str]:
    path = directory / "src" / "poker_claims_lab" / mutant.file
    text = path.read_text(encoding="utf-8")
    count = text.count(mutant.old)
    if count != 1:
        return False, f"target text found {count} times in {mutant.file}"
    path.write_text(text.replace(mutant.old, mutant.new, 1), encoding="utf-8")
    return True, ""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--only", action="append", help="run one mutant id (repeatable)")
    parser.add_argument("--list", action="store_true", help="print the catalogue and exit")
    parser.add_argument("--keep", action="store_true", help="keep the temporary directories")
    args = parser.parse_args(argv)

    if args.list:
        for m in MUTANTS:
            print(f"{m.id:<28} {m.kind:<13} {m.file:<12} {'must-kill' if m.must_kill else 'equivalent?':<11} {m.description}")
        return 0

    selected = [m for m in MUTANTS if not args.only or m.id in args.only]
    if not selected:
        print(f"unknown mutant id(s): {args.only}", file=sys.stderr)
        return 2

    tests = sorted({t for m in selected for t in m.tests})
    print(f"mutation check: {len(selected)} mutant(s), baseline tests: {', '.join(tests)}")
    base_dir = Path(tempfile.mkdtemp(prefix="pcl-mut-base-"))
    try:
        copy_repository(base_dir)
        origin = check_import_origin(base_dir)
        if str(base_dir) not in origin:
            print(f"ABORT: tests would import {origin}, not the mutated copy", file=sys.stderr)
            return 2
        passed, summary, elapsed = run_tests(base_dir, tuple(tests))
        if not passed:
            print(f"ABORT: the unmutated baseline fails ({summary})", file=sys.stderr)
            return 2
        print(f"baseline: pass in {elapsed:.1f}s\n")
    finally:
        if not args.keep:
            shutil.rmtree(base_dir, ignore_errors=True)

    survivors: list[tuple[Mutant, str]] = []
    invalid: list[tuple[Mutant, str]] = []
    killed = 0
    print(f"{'mutant':<28} {'kind':<13} {'result':<9} {'time':>6}  detail")
    print("-" * 96)
    for mutant in selected:
        directory = Path(tempfile.mkdtemp(prefix=f"pcl-mut-{mutant.id}-"))
        try:
            copy_repository(directory)
            applied, problem = apply_mutant(directory, mutant)
            if not applied:
                invalid.append((mutant, problem))
                print(f"{mutant.id:<28} {mutant.kind:<13} {'INVALID':<9} {'—':>6}  {problem}")
                continue
            passed, summary, elapsed = run_tests(directory, mutant.tests)
            if passed:
                survivors.append((mutant, summary))
                print(f"{mutant.id:<28} {mutant.kind:<13} {'survived':<9} {elapsed:5.1f}s  {summary}")
            else:
                killed += 1
                print(f"{mutant.id:<28} {mutant.kind:<13} {'killed':<9} {elapsed:5.1f}s  {summary}")
        finally:
            if not args.keep:
                shutil.rmtree(directory, ignore_errors=True)

    print("-" * 96)
    print(f"{killed} killed, {len(survivors)} survived, {len(invalid)} invalid, of {len(selected)} mutant(s)")
    if survivors:
        print("\nsurviving mutants (each needs either a new test or an equivalence argument):")
        for mutant, _ in survivors:
            print(f"  - {mutant.id} ({mutant.kind}, {mutant.file}): {mutant.description}")
            print(f"    {mutant.note or 'no equivalence argument yet: treat as a test gap'}")
    if invalid:
        print("\ninvalid mutants (the catalogue is stale):")
        for mutant, problem in invalid:
            print(f"  - {mutant.id}: {problem}")

    missed = [m for m, _ in survivors if m.must_kill]
    if missed:
        print(f"\nFAIL: {len(missed)} must-kill mutant(s) survived: {', '.join(m.id for m in missed)}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
