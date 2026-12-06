"""Load, validate and version the metadata of claim sheets.

A claim sheet is a Markdown file in ``claims/`` that starts with a TOML
front-matter block delimited by ``+++`` lines. The front matter holds the
machine-checkable part of the sheet; the Markdown body holds the argument.

The front matter may be wrapped in an HTML comment (a ``<!--`` line before
the first ``+++`` and a ``-->`` line after the second), so that GitHub does
not display it as raw text. ``python -m poker_claims_lab render`` then turns
it into a readable header (see ``render.py``).

Schema 2 separates four things that used to share one ``status`` field
(docs/PROTOCOL.md, issue #19):

* what the evidence says about the hypothesis -- ``outcome``;
* what kind of evidence that is -- ``evidence_types``;
* how far the work has got -- ``maturity``;
* whether anyone else has checked it -- ``review``.

Each sheet also states the hypothesis's ``quantifier``, its
``strongest_form`` and the ``weaker_forms`` that survive, plus two kinds of
validity: ``model_validity`` (is the model solved exactly?) and
``external_validity`` (was it tested on real players' data?). A sheet can
carry ``subclaims``: separately reported propositions that must not be
merged into one verdict (STAT-005, GTO-002).

``validate`` rejects metadata that contradicts itself: a counter-example to
a universal statement, an empirical claim that was never tested on data, a
"reviewed" sheet with no review record, and so on. ``transition_problems``
rejects a verdict that improved without new evidence.
"""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

#: Version of the front-matter schema. Bump it when a field's meaning changes.
SCHEMA_VERSION = 2

#: What the listed evidence says about the hypothesis. See docs/PROTOCOL.md.
OUTCOMES = {
    "supported": "Proof or replicated evidence supports the claim within its scope.",
    "contradicted": "Reproducible evidence contradicts the claim as stated, in its scope.",
    "conditional": "Holds only under the assumptions listed in the sheet.",
    "inconclusive": "The evidence gathered can neither support nor contradict the claim.",
    "not-assessed": "Not assessed yet: tooling, data or review still missing.",
}

#: Kinds of evidence. A sheet lists every kind it actually rests on.
EVIDENCE_TYPES = {
    "proof": "A written derivation, or an exact computation on a model small enough to solve.",
    "counterexample": "A concrete, reproducible case that contradicts the statement as written.",
    "simulation": "Seeded Monte Carlo: reproducible, but not a proof of the general statement.",
    "empirical": "Hand-history data, pre-registered and analysed out of sample.",
}

#: How far the work has got, independent of what it concludes.
MATURITY_LEVELS = {
    "exploratory": "Exploration: the question or the tooling is still being set up.",
    "provisional": "The argument is complete but no independent review has checked it.",
    "established": "Checked by an independent reviewer against a recorded revision.",
    "deprecated": "Superseded: kept for the record, no longer maintained.",
}

#: Which logical form the hypothesis has; it fixes what a counter-example proves.
QUANTIFIERS = {
    "universal": "Every case in scope ('always', 'any', 'never'). One counter-example refutes it.",
    "existential": "At least one case in scope.",
    "prevalence": "A share, frequency or proportion in a population ('about 80 %').",
    "comparative": "A ranking or a comparison between policies ('X beats Y').",
    "methodological": "A statement about how to study or measure, not about the game.",
}

#: Is the model solved exactly, approximately, or only simulated?
MODEL_VALIDITY = {
    "exact": "Exact values: closed form or exhaustive enumeration of the model.",
    "approximate": "Closed-form or asymptotic approximations (normal, cluster-robust...).",
    "simulated": "Monte Carlo estimates only.",
    "mixed": "Exact for part of the argument, approximate or sampled for another part.",
}

#: Was the result tested outside the model, on real players' data?
EXTERNAL_VALIDITY = {
    "untested": "Not tested on real hand histories.",
    "argued": "Argued from the model; real data would be needed to test it.",
    "tested": "Tested out of sample on real, anonymised hand histories.",
}

#: Where a sheet stands in independent review. See docs/REVIEW_LEDGER.md.
REVIEW_STATES = ("unreviewed", "in-review", "reviewed")

#: Evidence a given outcome cannot be stated without.
MIN_EVIDENCE = {
    "supported": {"proof", "empirical"},
    "contradicted": {"proof", "counterexample"},
    "conditional": {"proof", "counterexample", "simulation", "empirical"},
    "inconclusive": {"proof", "counterexample", "simulation", "empirical"},
    "not-assessed": set(),
}

#: The public review ledger: one row per sheet, whatever its review state.
LEDGER = "docs/REVIEW_LEDGER.md"

ID_PATTERN = re.compile(r"^[A-Z]+-\d{3}$")

REQUIRED_FIELDS = (
    "schema",
    "id",
    "title",
    "claim",
    "quantifier",
    "strongest_form",
    "weaker_forms",
    "scope",
    "assumptions",
    "method",
    "outcome",
    "evidence_types",
    "maturity",
    "model_validity",
    "external_validity",
    "evidence",
    "references",
    "review",
)

OPTIONAL_FIELDS = ("subclaims", "experiments")

#: Fields of one sub-hypothesis. It reports its own outcome, never the sheet's.
SUB_REQUIRED = ("id", "statement", "outcome", "evidence_types")
SUB_OPTIONAL = ("quantifier", "note")


@dataclass(frozen=True)
class Subclaim:
    id: str
    statement: str
    outcome: str
    evidence_types: list[str]
    quantifier: str = "universal"
    note: str = ""


@dataclass(frozen=True)
class Claim:
    schema: int
    id: str
    title: str
    claim: str
    quantifier: str
    strongest_form: str
    weaker_forms: list[str]
    scope: str
    assumptions: list[str]
    method: str
    outcome: str
    evidence_types: list[str]
    maturity: str
    model_validity: str
    external_validity: str
    evidence: list[str]
    references: list[str]
    review: str
    subclaims: list[Subclaim] = field(default_factory=list)
    experiments: list[str] = field(default_factory=list)
    body: str = ""
    path: Path | None = field(default=None, compare=False)


class ClaimFormatError(ValueError):
    """A claim sheet does not follow the expected format."""


def repo_root() -> Path:
    """Repository root when running from a source checkout."""
    return Path(__file__).resolve().parents[2]


def front_matter_bounds(lines: list[str], where: str = "") -> tuple[int, int, int]:
    """Indices of the opening ``+++``, the closing ``+++`` and the first body line."""
    commented = bool(lines) and lines[0].strip() == "<!--"
    start = 1 if commented else 0
    if len(lines) <= start or lines[start].strip() != "+++":
        raise ClaimFormatError(f"{where}missing opening '+++' front-matter line")
    try:
        end = next(i for i in range(start + 1, len(lines)) if lines[i].strip() == "+++")
    except StopIteration:
        raise ClaimFormatError(f"{where}missing closing '+++' front-matter line") from None
    body_start = end + 1
    if commented:
        if len(lines) <= body_start or lines[body_start].strip() != "-->":
            raise ClaimFormatError(f"{where}front matter opened with '<!--' must close with '-->' after '+++'")
        body_start += 1
    if any("-->" in line for line in lines[start:end]):
        raise ClaimFormatError(f"{where}front matter must not contain '-->'")
    return start, end, body_start


def _parse_subclaims(raw: list, where: str) -> list[Subclaim]:
    if not isinstance(raw, list):
        raise ClaimFormatError(f"{where}subclaims must be a list of [[subclaims]] tables")
    out = []
    for item in raw:
        if not isinstance(item, dict):
            raise ClaimFormatError(f"{where}each subclaim must be a [[subclaims]] table")
        missing = [k for k in SUB_REQUIRED if k not in item]
        unknown = sorted(set(item) - set(SUB_REQUIRED) - set(SUB_OPTIONAL))
        if missing or unknown:
            raise ClaimFormatError(f"{where}subclaim: missing fields {missing}, unknown fields {unknown}")
        out.append(Subclaim(**item))
    return out


def parse_claim(text: str, path: Path | None = None) -> Claim:
    where = f"{path}: " if path else ""
    lines = text.splitlines()
    start, end, body_start = front_matter_bounds(lines, where)
    try:
        meta = tomllib.loads("\n".join(lines[start + 1 : end]))
    except tomllib.TOMLDecodeError as exc:
        raise ClaimFormatError(f"{where}invalid TOML front matter: {exc}") from exc
    missing = [name for name in REQUIRED_FIELDS if name not in meta]
    if missing:
        raise ClaimFormatError(f"{where}missing fields: {', '.join(missing)}")
    unknown = sorted(set(meta) - set(REQUIRED_FIELDS) - set(OPTIONAL_FIELDS))
    if unknown:
        raise ClaimFormatError(f"{where}unknown fields: {', '.join(unknown)}")
    if meta.get("schema") != SCHEMA_VERSION:
        raise ClaimFormatError(
            f"{where}schema = {meta.get('schema')!r} but this version reads schema {SCHEMA_VERSION}"
        )
    meta["subclaims"] = _parse_subclaims(meta.get("subclaims", []), where)
    meta.setdefault("experiments", [])
    body = "\n".join(lines[body_start:]).strip()
    return Claim(**meta, body=body, path=path)


def _vocabulary_problems(name: str, value, allowed: dict[str, str], where: str = "") -> list[str]:
    if value not in allowed:
        return [f"{where}{name} {value!r} not in {sorted(allowed)}"]
    return []


def _evidence_problems(outcome: str, types: list[str], external: str, where: str = "") -> list[str]:
    """Rules linking an outcome to the kind of evidence that can carry it."""
    problems: list[str] = []
    kinds = set(types)
    needed = MIN_EVIDENCE.get(outcome, set())
    if outcome == "not-assessed" and kinds:
        problems.append(f"{where}outcome 'not-assessed' must leave evidence_types empty: nothing was assessed")
    elif outcome != "not-assessed" and not kinds:
        problems.append(f"{where}outcome {outcome!r} needs at least one evidence type")
    elif outcome in ("supported", "conditional") and not kinds & needed:
        problems.append(f"{where}outcome {outcome!r} needs one of {sorted(needed)}, got {sorted(kinds)}")
    if kinds and "empirical" in kinds and external != "tested":
        problems.append(f"{where}empirical evidence needs external_validity = \"tested\"")
    if external == "tested" and "empirical" not in kinds:
        problems.append(f"{where}external_validity = \"tested\" needs empirical evidence")
    return problems


def validate(claim: Claim, root: Path | None = None) -> list[str]:
    """Return the problems found in one sheet (empty list when valid)."""
    problems: list[str] = []
    if not ID_PATTERN.match(claim.id):
        problems.append(f"id {claim.id!r} must look like 'EV-001'")
    if claim.path is not None and claim.path.stem != claim.id:
        problems.append(f"file name {claim.path.name!r} must match id {claim.id!r}")
    problems += _vocabulary_problems("outcome", claim.outcome, OUTCOMES)
    problems += _vocabulary_problems("quantifier", claim.quantifier, QUANTIFIERS)
    problems += _vocabulary_problems("maturity", claim.maturity, MATURITY_LEVELS)
    problems += _vocabulary_problems("model_validity", claim.model_validity, MODEL_VALIDITY)
    problems += _vocabulary_problems("external_validity", claim.external_validity, EXTERNAL_VALIDITY)
    if claim.review not in REVIEW_STATES:
        problems.append(f"review {claim.review!r} not in {list(REVIEW_STATES)}")
    for name in ("title", "claim", "scope", "method", "strongest_form"):
        if not str(getattr(claim, name)).strip():
            problems.append(f"{name} is empty")
    for name in ("assumptions", "evidence", "references", "weaker_forms", "experiments", "evidence_types"):
        value = getattr(claim, name)
        if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
            problems.append(f"{name} must be a list of strings")
    if not claim.assumptions:
        problems.append("at least one assumption must be stated")

    types = list(claim.evidence_types)
    problems += _evidence_problems(claim.outcome, types, claim.external_validity)
    if "empirical" in types and not claim.evidence:
        problems.append("empirical evidence must point to an evidence path")
    if claim.quantifier == "universal" and claim.outcome == "contradicted" and "counterexample" not in types:
        problems.append("a contradicted universal claim needs a counter-example in evidence_types")
    if claim.quantifier == "prevalence" and claim.outcome in ("supported", "contradicted") and "empirical" not in types:
        problems.append("a prevalence claim settled by evidence needs empirical evidence")
    if claim.outcome == "contradicted" and not claim.weaker_forms:
        problems.append(
            "a contradicted claim must list the weaker forms that survive, "
            "or the single entry \"none identified\" with a reason"
        )
    if claim.outcome == "not-assessed" and claim.maturity != "exploratory":
        problems.append("an unassessed claim is 'exploratory', not 'provisional' or 'established'")
    if claim.maturity == "established" and claim.review != "reviewed":
        problems.append("maturity 'established' needs review 'reviewed'")

    seen: set[str] = set()
    for sub in claim.subclaims:
        prefix = f"{claim.id}-"
        if not sub.id.startswith(prefix) or not sub.id[len(prefix) :]:
            problems.append(f"subclaim id {sub.id!r} must start with {prefix!r}")
        if sub.id in seen:
            problems.append(f"duplicate subclaim id {sub.id!r}")
        seen.add(sub.id)
        if not sub.statement.strip():
            problems.append(f"{sub.id}: statement is empty")
        problems += _vocabulary_problems("outcome", sub.outcome, OUTCOMES, where=f"{sub.id}: ")
        problems += _vocabulary_problems("quantifier", sub.quantifier, QUANTIFIERS, where=f"{sub.id}: ")
        for kind in sub.evidence_types:
            problems += _vocabulary_problems("evidence type", kind, EVIDENCE_TYPES, where=f"{sub.id}: ")
        problems += _evidence_problems(sub.outcome, list(sub.evidence_types), claim.external_validity, where=f"{sub.id}: ")

    if root is not None:
        for rel in claim.evidence:
            if not (root / rel).exists():
                problems.append(f"evidence path {rel!r} does not exist")
        records = ledger_records(root).get(claim.id, [])
        if claim.review == "reviewed":
            if not any(r["state"] == "reviewed" and r["reviewer"] and r["commit"] and r["evidence"] for r in records):
                problems.append(
                    f"review 'reviewed' needs a row in {LEDGER} with a reviewer, a commit and evidence of the review"
                )
        elif not records:
            problems.append(f"missing from {LEDGER}: every sheet needs a review row")
    if not claim.body:
        problems.append("the Markdown body is empty")
    return problems


def transition_problems(old: Claim, new: Claim) -> list[str]:
    """Problems with moving from revision ``old`` to revision ``new`` of one sheet.

    Used by tests and by ``python -m poker_claims_lab check --diff``: a verdict
    may only improve when the evidence it rests on changed, and evidence can
    only be added, not quietly dropped.
    """
    problems: list[str] = []
    if old.id != new.id:
        problems.append(f"id changed from {old.id} to {new.id}")
        return problems
    dropped = set(old.evidence) - set(new.evidence)
    if dropped:
        problems.append(f"evidence removed: {sorted(dropped)}")
    evidence_changed = dropped or set(old.evidence) != set(new.evidence) or set(old.evidence_types) != set(new.evidence_types)
    if old.outcome != new.outcome and not evidence_changed:
        problems.append(
            f"outcome changed from {old.outcome!r} to {new.outcome!r} without new or changed evidence"
        )
    if old.review == "unreviewed" and new.review == "reviewed":
        problems.append("review jumps from 'unreviewed' to 'reviewed': record an in-review step first")
    order = list(MATURITY_LEVELS)
    if order.index(old.maturity) < order.index(new.maturity) - 1:
        problems.append(f"maturity jumps from {old.maturity!r} to {new.maturity!r}")
    return problems


def parse_ledger(text: str) -> list[dict[str, str]]:
    """Rows of docs/REVIEW_LEDGER.md, one dict per sheet reviewed."""
    rows = []
    for line in text.splitlines():
        if not line.startswith("| ["):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 6:
            continue
        sheet = re.match(r"\[([A-Z]+-\d{3})\]", cells[0])
        if not sheet:
            continue
        rows.append(
            {
                "id": sheet.group(1),
                "scope": cells[1],
                "reviewer": cells[2].strip("` "),
                "commit": cells[3].strip("` "),
                "evidence": "" if cells[4] in ("—", "-") else cells[4],
                "state": cells[5].strip("` ").lower(),
            }
        )
    return rows


def ledger_records(root: Path | None = None) -> dict[str, list[dict[str, str]]]:
    """Review rows per claim id (empty dict when the ledger is missing)."""
    root = root or repo_root()
    path = root / LEDGER
    if not path.exists():
        return {}
    out: dict[str, list[dict[str, str]]] = {}
    for row in parse_ledger(path.read_text(encoding="utf-8")):
        out.setdefault(row["id"], []).append(row)
    return out


def load_claims(directory: Path | None = None) -> list[Claim]:
    directory = directory or repo_root() / "claims"
    paths = sorted(directory.glob("*.md"))
    return [parse_claim(p.read_text(encoding="utf-8"), p) for p in paths]
