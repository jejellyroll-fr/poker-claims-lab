"""Load and validate claim sheets.

A claim sheet is a Markdown file in ``claims/`` that starts with a TOML
front-matter block delimited by ``+++`` lines. The front matter holds the
machine-checkable part of the sheet (status, assumptions, evidence...); the
Markdown body holds the argument itself.

The front matter may be wrapped in an HTML comment (a ``<!--`` line before
the first ``+++`` and a ``-->`` line after the second), so that GitHub does
not display it as raw text. ``python -m poker_claims_lab render`` then turns
it into a readable header (see ``render.py``).
"""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

#: Verdicts a claim can carry. See docs/PROTOCOL.md for their exact meaning.
STATUSES = {
    "open": "Not assessed yet: tooling or data still missing.",
    "conditional": "Holds only under the assumptions listed in the sheet.",
    "counterexample": "A reproducible counter-example refutes the claim as stated.",
    "supported": "Proof or replicated evidence supports the claim within its scope.",
    "refuted": "Evidence contradicts the claim across its stated scope.",
}

#: Where a sheet stands in independent review.
REVIEW_STATES = ("unreviewed", "in-review", "reviewed")

ID_PATTERN = re.compile(r"^[A-Z]+-\d{3}$")

REQUIRED_FIELDS = (
    "id",
    "title",
    "claim",
    "status",
    "review",
    "scope",
    "assumptions",
    "method",
    "evidence",
    "references",
)


@dataclass(frozen=True)
class Claim:
    id: str
    title: str
    claim: str
    status: str
    review: str
    scope: str
    assumptions: list[str]
    method: str
    evidence: list[str]
    references: list[str]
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
    unknown = sorted(set(meta) - set(REQUIRED_FIELDS))
    if unknown:
        raise ClaimFormatError(f"{where}unknown fields: {', '.join(unknown)}")
    body = "\n".join(lines[body_start:]).strip()
    return Claim(**meta, body=body, path=path)


def validate(claim: Claim, root: Path | None = None) -> list[str]:
    """Return the problems found in one sheet (empty list when valid)."""
    problems = []
    if not ID_PATTERN.match(claim.id):
        problems.append(f"id {claim.id!r} must look like 'EV-001'")
    if claim.path is not None and claim.path.stem != claim.id:
        problems.append(f"file name {claim.path.name!r} must match id {claim.id!r}")
    if claim.status not in STATUSES:
        problems.append(f"status {claim.status!r} not in {sorted(STATUSES)}")
    if claim.review not in REVIEW_STATES:
        problems.append(f"review {claim.review!r} not in {list(REVIEW_STATES)}")
    for name in ("title", "claim", "scope", "method"):
        if not str(getattr(claim, name)).strip():
            problems.append(f"{name} is empty")
    for name in ("assumptions", "evidence", "references"):
        value = getattr(claim, name)
        if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
            problems.append(f"{name} must be a list of strings")
    if not claim.assumptions:
        problems.append("at least one assumption must be stated")
    if claim.status in ("counterexample", "conditional", "supported", "refuted"):
        if not claim.evidence:
            problems.append(f"status {claim.status!r} requires at least one evidence path")
    if root is not None:
        for rel in claim.evidence:
            if not (root / rel).exists():
                problems.append(f"evidence path {rel!r} does not exist")
    if not claim.body:
        problems.append("the Markdown body is empty")
    return problems


def load_claims(directory: Path | None = None) -> list[Claim]:
    directory = directory or repo_root() / "claims"
    paths = sorted(directory.glob("*.md"))
    return [parse_claim(p.read_text(encoding="utf-8"), p) for p in paths]
