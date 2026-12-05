"""Claim sheets, English and French, render cleanly on GitHub.

GitHub runs Markdown before maths: inside ``$...$`` and ``$$...$$`` it eats
the backslash of ``\\,`` and ``\\;`` and escapes ``<`` and ``>`` twice. Display
maths therefore goes in ```math fences (left untouched), and inline maths
uses ``\\lt`` / ``\\gt``.
"""

import re
from dataclasses import dataclass
from pathlib import Path

import pytest

from poker_claims_lab.claims import load_claims, repo_root
from poker_claims_lab.render import BEGIN, END, _split

CLAIMS = load_claims()
FR_DIR = repo_root() / "claims" / "fr"

SECTIONS = {
    "en": ("## 💡 In one minute", "## ⚖️ Verdict", "## 🔁 Reproduce"),
    "fr": ("## 💡 En une minute", "## ⚖️ Verdict", "## 🔁 Reproduire"),
}


@dataclass(frozen=True)
class Sheet:
    id: str
    lang: str
    path: Path
    status: str
    text: str

    @property
    def body(self) -> str:
        """Everything after the front matter, generated header included."""
        return self.text.split("-->", 1)[1].lstrip("\n")

    def __str__(self) -> str:
        return f"{self.lang}/{self.id}"


SHEETS = [Sheet(c.id, "en", c.path, c.status, c.path.read_text(encoding="utf-8")) for c in CLAIMS] + [
    Sheet(c.id, "fr", FR_DIR / f"{c.id}.md", c.status, (FR_DIR / f"{c.id}.md").read_text(encoding="utf-8"))
    for c in CLAIMS
    if (FR_DIR / f"{c.id}.md").exists()
]


def prose(body: str) -> str:
    """The body without fenced blocks (code, math, mermaid)."""
    return re.sub(r"^```.*?^```", "", body, flags=re.S | re.M)


def test_every_claim_has_a_french_sheet():
    assert sorted(s.id for s in SHEETS if s.lang == "fr") == sorted(c.id for c in CLAIMS)


@pytest.mark.parametrize("sheet", SHEETS, ids=str)
def test_no_dollar_display_blocks(sheet):
    assert "$$" not in prose(sheet.body), "use a ```math fence for display maths"


@pytest.mark.parametrize("sheet", SHEETS, ids=str)
def test_inline_math_is_github_safe(sheet):
    for segment in re.findall(r"(?<![\\$])\$(?!\$)([^$\n]+?)\$", prose(sheet.body)):
        for bad in ("<", ">", "\\,", "\\;", "\\!", "\\{", "\\}", "\\%", "*", "}_"):
            assert bad not in segment, f"{bad!r} in inline maths ${segment}$"


@pytest.mark.parametrize("sheet", SHEETS, ids=str)
def test_sheet_has_generated_header_and_sections(sheet):
    assert sheet.body.startswith(BEGIN) and END in sheet.body
    for heading in SECTIONS[sheet.lang]:
        assert heading in sheet.body, f"missing section {heading!r}"


VERDICT_BOX = {
    "open": "[!NOTE]",
    "conditional": "[!WARNING]",
    "counterexample": "[!CAUTION]",
    "refuted": "[!CAUTION]",
    "supported": "[!TIP]",
}


@pytest.mark.parametrize("sheet", SHEETS, ids=str)
def test_verdict_box_matches_status(sheet):
    verdict = sheet.body.split("## ⚖️ Verdict", 1)[1].split("\n## ", 1)[0]
    assert VERDICT_BOX[sheet.status] in verdict


@pytest.mark.parametrize("sheet", SHEETS, ids=str)
def test_relative_links_resolve(sheet):
    """Every relative link (sheet to sheet, sheet to docs, examples, tests) points to a file."""
    for target in re.findall(r"\]\(([^)\s#]+)(?:#[^)]*)?\)", sheet.text):
        if "://" in target:
            continue
        assert (sheet.path.parent / target).resolve().exists(), f"broken link {target}"


@pytest.mark.parametrize("sheet", [s for s in SHEETS if s.lang == "fr"], ids=str)
def test_french_sheet_keeps_the_english_maths(sheet):
    """A translation changes the words, not the maths: same number of fences of each kind."""
    english = (repo_root() / "claims" / f"{sheet.id}.md").read_text(encoding="utf-8")

    def fences(text: str) -> list[str]:
        return re.findall(r"^```(\w+)", _split(text)[1], flags=re.M)

    assert sorted(fences(sheet.text)) == sorted(fences(english))
