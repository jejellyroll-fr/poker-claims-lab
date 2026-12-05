"""Generate the readable header of each claim sheet from its front matter.

GitHub does not render TOML front matter: left visible, it shows up as a
wall of ``key = value`` text. Sheets therefore keep their front matter in
an HTML comment, and this module writes a header between two markers right
after it: title, coloured verdict and review badges, the claim in a quote,
a summary card (scope, method, evidence, references) and the assumptions.

``python -m poker_claims_lab render`` rewrites the headers;
``python -m poker_claims_lab check`` fails if one is out of date, so the
header can never drift away from the machine-checked metadata.
"""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import quote

from .claims import STATUSES, Claim, front_matter_bounds, parse_claim, repo_root

BEGIN = "<!-- BEGIN GENERATED HEADER: edit the front matter above, then run `python -m poker_claims_lab render` -->"
END = "<!-- END GENERATED HEADER -->"

#: Badge colour, emoji and short label of each verdict.
STATUS_STYLE = {
    "open": ("8c959f", "⚪", "Open"),
    "conditional": ("bf8700", "🟠", "Conditional"),
    "counterexample": ("cf222e", "🔴", "Counter-example"),
    "supported": ("1a7f37", "🟢", "Supported"),
    "refuted": ("82071e", "⛔", "Refuted"),
}

REVIEW_STYLE = {
    "unreviewed": ("8c959f", "not yet checked by a second contributor"),
    "in-review": ("0969da", "being checked by a second contributor"),
    "reviewed": ("1a7f37", "checked by a contributor other than its author"),
}


def _badge(label: str, message: str, colour: str) -> str:
    def esc(s: str) -> str:
        return quote(s.replace("-", "--").replace("_", "__").replace(" ", "_"), safe="")

    url = f"https://img.shields.io/badge/{esc(label)}-{esc(message)}-{colour}?style=for-the-badge"
    return f'<img alt="{label}: {message}" src="{url}">'


def short_label(authors: str) -> str:
    """'Brown, N., & Sandholm, T.' -> 'Brown & Sandholm'; three or more -> 'X et al.'."""
    initials = re.compile(r"^(?:[A-Z]\.\s?)+$")
    names = [t.strip().removeprefix("& ").strip() for t in authors.split(", ")]
    surnames = [n for n in names if n and not initials.match(n)]
    if len(surnames) == 1:
        return surnames[0]
    if len(surnames) == 2:
        return f"{surnames[0]} & {surnames[1]}"
    return f"{surnames[0]} et al."


def load_references(path: Path | None = None) -> dict[str, tuple[str, str]]:
    """Map each key of docs/REFERENCES.md to ``(short citation, URL)``."""
    path = path or repo_root() / "docs" / "REFERENCES.md"
    refs = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*`([a-z0-9]+)`\s*\|\s*(.+?)\s*\((\d{4})\)\..*?(https://\S+?)\s*\|\s*$", line)
        if m:
            key, authors, year, url = m.groups()
            refs[key] = (f"{short_label(authors)} ({year})", url)
    return refs


def render_header(claim: Claim, refs: dict[str, tuple[str, str]]) -> str:
    colour, emoji, label = STATUS_STYLE[claim.status]
    review_colour, review_text = REVIEW_STYLE[claim.review]
    evidence = " · ".join(f"[`{e}`](../{e})" for e in claim.evidence) or "none yet"
    references = " · ".join(f"[{refs[r][0]}]({refs[r][1]})" if r in refs else f"`{r}`" for r in claim.references) or "—"
    assumptions = "\n".join(f"{i}. {a}" for i, a in enumerate(claim.assumptions, 1))
    return "\n".join(
        [
            BEGIN,
            '<div align="center">',
            "",
            f"# {claim.id} · {claim.title}",
            "",
            f"{_badge('verdict', label, colour)} {_badge('review', claim.review, review_colour)}",
            "",
            "[← all claims](../README.md#the-corpus) · [how verdicts are reached](../docs/PROTOCOL.md)",
            "",
            "</div>",
            "",
            "> 💬 **Claim under test**",
            ">",
            f"> *{claim.claim}*",
            "",
            f"**Verdict:** {emoji} **{label}**. {STATUSES[claim.status]} "
            f"**Review:** {claim.review}, {review_text}.",
            "",
            "| 🗂️ **At a glance** | |",
            "| :-- | :-- |",
            f"| 🎯 **Scope** | {claim.scope} |",
            f"| 🧪 **Method** | {claim.method} |",
            f"| 📂 **Evidence** | {evidence} |",
            f"| 📚 **References** | {references} |",
            "",
            "<details>",
            f"<summary>📌 <b>Assumptions the verdict depends on</b> ({len(claim.assumptions)})</summary>",
            "",
            assumptions,
            "",
            "</details>",
            "",
            END,
        ]
    )


def render_sheet(text: str, refs: dict[str, tuple[str, str]], path: Path | None = None) -> str:
    """Return the sheet with commented front matter and an up-to-date header."""
    claim = parse_claim(text, path)
    lines = text.splitlines()
    start, end, body_start = front_matter_bounds(lines)
    front = ["<!--", *lines[start : end + 1], "-->"]
    body = "\n".join(lines[body_start:]).strip("\n")
    if body.lstrip().startswith(BEGIN.split(":")[0]):
        stop = body.find(END)
        if stop < 0:
            raise ValueError(f"{path}: generated header has no end marker")
        body = body[stop + len(END) :]
    return "\n".join(front) + "\n" + render_header(claim, refs) + "\n\n" + body.strip("\n") + "\n"


def stale_sheets(directory: Path | None = None) -> list[Path]:
    """Sheets whose header (or front-matter wrapping) is not what render would write."""
    directory = directory or repo_root() / "claims"
    refs = load_references()
    return [p for p in sorted(directory.glob("*.md")) if render_sheet(p.read_text(encoding="utf-8"), refs, p) != p.read_text(encoding="utf-8")]


def render_all(directory: Path | None = None) -> list[Path]:
    """Rewrite every stale sheet; return the paths changed."""
    changed = stale_sheets(directory)
    refs = load_references()
    for p in changed:
        p.write_text(render_sheet(p.read_text(encoding="utf-8"), refs, p), encoding="utf-8")
    return changed
