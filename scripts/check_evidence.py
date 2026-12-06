"""Fail when a published number has drifted from its declared experiment.

    python scripts/check_evidence.py

Checks, in order:

1. the manifest is internally consistent (unique ids, known claim ids,
   existing evidence paths, units, seeds, tolerances for numeric outputs);
2. every recomputed value equals the value declared in ``results/manifest.toml``
   within its tolerance;
3. every recomputed value equals the committed ``results/evidence.jsonl``
   within its tolerance (a hand-edited evidence file fails here);
4. every ``display`` string -- the rounded form quoted in a sheet -- still
   appears in the file listed in ``displays_in`` (a hand-edited sheet fails
   here).

It reports the offending experiment ids and exits 1 if anything is wrong.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import regenerate_evidence as R  # noqa: E402
from poker_claims_lab.claims import load_claims  # noqa: E402

#: Fields every experiment must declare.
REQUIRED = ("id", "title", "claims", "script", "test", "kind", "units", "seed", "backend", "method", "inputs", "outputs")
KINDS = {"exact", "stochastic"}


def _as_float(value) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def manifest_problems(manifest: dict, root: Path | None = None) -> list[str]:
    """Structural checks on results/manifest.toml itself."""
    root = root or R.ROOT
    problems: list[str] = []
    experiments = manifest.get("experiment", [])
    if not experiments:
        return ["results/manifest.toml declares no experiment"]
    claim_ids = {c.id for c in load_claims(root / "claims")}
    seen: set[str] = set()
    for exp in experiments:
        name = exp.get("id", "<missing id>")
        missing = [key for key in REQUIRED if key not in exp]
        if missing:
            problems.append(f"{name}: missing fields {missing}")
            continue
        if name in seen:
            problems.append(f"{name}: duplicate experiment id")
        seen.add(name)
        if exp["kind"] not in KINDS:
            problems.append(f"{name}: kind {exp['kind']!r} not in {sorted(KINDS)}")
        if not str(exp["units"]).strip() or not str(exp["method"]).strip():
            problems.append(f"{name}: units and method must be non-empty")
        if not isinstance(exp["seed"], int):
            problems.append(f"{name}: seed must be an integer (0 when the experiment has no RNG)")
        for claim in exp["claims"]:
            if claim not in claim_ids:
                problems.append(f"{name}: unknown claim {claim!r}")
        for key in ("script", "test"):
            if not (root / exp[key]).exists():
                problems.append(f"{name}: {key} path {exp[key]!r} does not exist")
        names: set[str] = set()
        for output in exp["outputs"]:
            out_name = output.get("name", "<missing name>")
            if out_name in names:
                problems.append(f"{name}: duplicate output {out_name!r}")
            names.add(out_name)
            value = output.get("value")
            if _as_float(value) is not None and "tolerance" not in output:
                problems.append(f"{name}.{out_name}: numeric output without a tolerance")
            if "display" in output:
                if "displays_in" not in output or not output["displays_in"]:
                    problems.append(f"{name}.{out_name}: display without displays_in")
                for rel in output.get("displays_in", []):
                    if not (root / rel).exists():
                        problems.append(f"{name}.{out_name}: displays_in path {rel!r} does not exist")
    for key in ("illustrative", "untraced"):
        for entry in manifest.get(key, []):
            if not all(str(entry.get(field, "")).strip() for field in ("where", "what", "why")):
                problems.append(f"[[{key}]]: every entry needs where, what and why")
    return problems


def _close(computed: str, declared, tolerance: float) -> bool:
    a, b = _as_float(computed), _as_float(declared)
    if a is None or b is None:
        return str(computed) == str(declared)
    return abs(a - b) <= tolerance


def declared_value_problems(manifest: dict, rows: list[dict]) -> list[str]:
    """Recomputed values against the values declared in the manifest."""
    fresh = {row["id"]: row["outputs"] for row in rows}
    problems: list[str] = []
    for exp in manifest.get("experiment", []):
        name = exp["id"]
        if name not in fresh:
            problems.append(f"{name}: declared but not run")
            continue
        for output in exp["outputs"]:
            out_name = output["name"]
            if out_name not in fresh[name]:
                problems.append(f"{name}.{out_name}: declared output not produced")
                continue
            if not _close(fresh[name][out_name], output["value"], float(output.get("tolerance", 0.0))):
                problems.append(
                    f"{name}.{out_name}: computed {fresh[name][out_name]} but the manifest declares {output['value']}"
                )
        extra = sorted(set(fresh[name]) - {o["name"] for o in exp["outputs"]})
        if extra:
            problems.append(f"{name}: computed outputs not declared: {extra}")
    return problems


def evidence_problems(manifest: dict, rows: list[dict], path: Path | None = None) -> list[str]:
    """The committed results/evidence.jsonl against the fresh regeneration."""
    path = path or R.EVIDENCE
    if not path.exists():
        return [f"{path.name} is missing: run `python scripts/regenerate_evidence.py`"]
    try:
        committed = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    except json.JSONDecodeError as exc:
        return [f"{path.name}: invalid JSON line ({exc})"]
    tolerances = {
        (exp["id"], output["name"]): float(output.get("tolerance", 0.0))
        for exp in manifest.get("experiment", [])
        for output in exp["outputs"]
    }
    fresh = {row["id"]: row for row in rows}
    seen = {row["id"]: row for row in committed}
    problems: list[str] = []
    for exp_id in sorted(set(fresh) | set(seen)):
        if exp_id not in fresh:
            problems.append(f"{exp_id}: committed but no longer declared")
            continue
        if exp_id not in seen:
            problems.append(f"{exp_id}: declared but missing from {path.name}")
            continue
        outputs = fresh[exp_id]["outputs"]
        for name in sorted(set(outputs) | set(seen[exp_id].get("outputs", {}))):
            if name not in seen[exp_id].get("outputs", {}):
                problems.append(f"{exp_id}.{name}: missing from {path.name}")
            elif name not in outputs:
                problems.append(f"{exp_id}.{name}: committed but no longer computed")
            elif not _close(outputs[name], seen[exp_id]["outputs"][name], tolerances.get((exp_id, name), 0.0)):
                problems.append(
                    f"{exp_id}.{name}: committed {seen[exp_id]['outputs'][name]} but regenerating gives {outputs[name]}"
                )
    return problems


def display_problems(manifest: dict, root: Path | None = None) -> list[str]:
    """Every rounded string quoted in a sheet must still be in that sheet."""
    root = root or R.ROOT
    problems = []
    for exp in manifest.get("experiment", []):
        for output in exp["outputs"]:
            if "display" not in output:
                continue
            for rel in output["displays_in"]:
                text = (root / rel).read_text(encoding="utf-8")
                if output["display"] not in text:
                    problems.append(
                        f"{exp['id']}.{output['name']}: {output['display']!r} is no longer in {rel}"
                    )
    return problems


def check(manifest: dict | None = None, rows: list[dict] | None = None, root: Path | None = None,
          evidence_path: Path | None = None) -> list[str]:
    """Every check, in one call; ``rows`` lets callers reuse a regeneration."""
    root = root or R.ROOT
    manifest = manifest or R.load_manifest(root / "results" / "manifest.toml")
    problems = manifest_problems(manifest, root)
    if problems:
        return problems
    rows = rows if rows is not None else R.run_all(manifest)
    return (
        declared_value_problems(manifest, rows)
        + evidence_problems(manifest, rows, evidence_path)
        + display_problems(manifest, root)
    )


def main() -> int:
    problems = check()
    for problem in problems:
        print(problem, file=sys.stderr)
    if problems:
        print(f"{len(problems)} evidence problem(s)", file=sys.stderr)
        return 1
    print("evidence is consistent with the manifest")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
