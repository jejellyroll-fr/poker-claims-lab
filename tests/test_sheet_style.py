"""Claim sheets, English and French, render cleanly on GitHub.

GitHub runs Markdown before maths: inside ``$...$`` and ``$$...$$`` it eats
the backslash of ``\\,`` and ``\\;`` and escapes ``<`` and ``>`` twice. Display
maths therefore goes in ```math fences (left untouched), and inline maths
uses ``\\lt`` / ``\\gt``.

GitHub's MathJax also refuses some macros, showing "The following macros
are not allowed" instead of the formula: ``\\operatorname`` (use
``\\mathrm``), and macros that define or load things.
"""

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

import pytest

from markdown_links import markdown_links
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
    outcome: str
    text: str

    @property
    def body(self) -> str:
        """Everything after the front matter, generated header included."""
        return self.text.split("-->", 1)[1].lstrip("\n")

    def __str__(self) -> str:
        return f"{self.lang}/{self.id}"


SHEETS = [Sheet(c.id, "en", c.path, c.outcome, c.path.read_text(encoding="utf-8")) for c in CLAIMS] + [
    Sheet(c.id, "fr", FR_DIR / f"{c.id}.md", c.outcome, (FR_DIR / f"{c.id}.md").read_text(encoding="utf-8"))
    for c in CLAIMS
    if (FR_DIR / f"{c.id}.md").exists()
]


def prose(body: str) -> str:
    """The body without fenced blocks (code, math, mermaid)."""
    return re.sub(r"^```.*?^```", "", body, flags=re.S | re.M)


def test_every_claim_has_a_french_sheet():
    assert sorted(s.id for s in SHEETS if s.lang == "fr") == sorted(c.id for c in CLAIMS)


GLOSSARIES = [repo_root() / "docs" / "GLOSSARY.md", repo_root() / "docs" / "GLOSSAIRE.md"]
MATHS_TEXTS = [(str(s), s.body) for s in SHEETS] + [(p.name, p.read_text(encoding="utf-8")) for p in GLOSSARIES]


@pytest.mark.parametrize("name, body", MATHS_TEXTS, ids=[n for n, _ in MATHS_TEXTS])
def test_no_dollar_display_blocks(name, body):
    assert "$$" not in prose(body), "use a ```math fence for display maths"


GITHUB_FORBIDDEN_MACROS = re.compile(
    r"\\(?:operatorname|DeclareMathOperator|newcommand|renewcommand|def|let|href|require|class|cssId|style|unicode)(?![a-zA-Z])"
)


def git_ls(*args: str) -> list[str]:
    """NUL-separated ``git ls-files`` paths, relative to the repository root."""
    listed = subprocess.run(
        ["git", "ls-files", "-z", *args], cwd=repo_root(), capture_output=True, text=True, check=True
    ).stdout
    return [name for name in listed.split("\0") if name]


#: Version-controlled Markdown, so a local run collects exactly what CI collects.
ALL_MARKDOWN = [repo_root() / name for name in git_ls("--", "*.md")]


def test_the_markdown_sweep_skips_markdown_git_ignores():
    root = repo_root()
    listed = {path.relative_to(root).as_posix() for path in ALL_MARKDOWN}
    ignored = set(git_ls("--others", "--ignored", "--exclude-standard", "--", "*.md"))
    assert listed, "no Markdown file is tracked"
    assert listed.isdisjoint(ignored), sorted(listed & ignored)
    assert all(path.is_file() and root in path.parents for path in ALL_MARKDOWN)


@pytest.mark.parametrize("path", ALL_MARKDOWN, ids=lambda p: str(p.relative_to(repo_root())))
def test_no_macro_github_refuses(path):
    """GitHub renders "The following macros are not allowed" for these."""
    found = GITHUB_FORBIDDEN_MACROS.findall(path.read_text(encoding="utf-8"))
    assert not found, f"macros GitHub refuses: {sorted(set(found))} (use \\mathrm{{...}} for operator names)"


@pytest.mark.parametrize("name, body", MATHS_TEXTS, ids=[n for n, _ in MATHS_TEXTS])
def test_inline_math_is_github_safe(name, body):
    for segment in re.findall(r"(?<![\\$])\$(?!\$)([^$\n]+?)\$", prose(body)):
        for bad in ("<", ">", "\\,", "\\;", "\\!", "\\{", "\\}", "\\%", "*", "}_"):
            assert bad not in segment, f"{bad!r} in inline maths ${segment}$"


@pytest.mark.parametrize("sheet", SHEETS, ids=str)
def test_sheet_has_generated_header_and_sections(sheet):
    assert sheet.body.startswith(BEGIN) and END in sheet.body
    for heading in SECTIONS[sheet.lang]:
        assert heading in sheet.body, f"missing section {heading!r}"


VERDICT_BOX = {
    "not-assessed": "[!NOTE]",
    "conditional": "[!WARNING]",
    "contradicted": "[!CAUTION]",
    "inconclusive": "[!NOTE]",
    "supported": "[!TIP]",
}


@pytest.mark.parametrize("sheet", SHEETS, ids=str)
def test_verdict_box_matches_status(sheet):
    verdict = sheet.body.split("## ⚖️ Verdict", 1)[1].split("\n## ", 1)[0]
    assert VERDICT_BOX[sheet.outcome] in verdict


LINKING_FILES = [s.path for s in SHEETS] + GLOSSARIES + [repo_root() / "README.md", repo_root() / "claims" / "fr" / "README.md"]


@pytest.mark.parametrize("path", LINKING_FILES, ids=lambda p: str(p.relative_to(repo_root())))
def test_relative_links_resolve(path):
    """Every relative link (sheet to sheet, sheet to docs, examples, tests) points to a file."""
    targets, undefined = markdown_links(path)
    assert not undefined, f"no [label]: path line defines {undefined}"
    broken = [
        target for target in targets if not (path.parent / target.split("#", 1)[0]).exists()
    ]
    assert not broken, f"broken link {broken}"


@pytest.mark.parametrize("sheet", [s for s in SHEETS if s.lang == "fr"], ids=str)
def test_french_sheet_keeps_the_english_maths(sheet):
    """A translation changes the words, not the maths: same number of fences of each kind."""
    english = (repo_root() / "claims" / f"{sheet.id}.md").read_text(encoding="utf-8")

    def fences(text: str) -> list[str]:
        return re.findall(r"^```(\w+)", _split(text)[1], flags=re.M)

    assert sorted(fences(sheet.text)) == sorted(fences(english))
