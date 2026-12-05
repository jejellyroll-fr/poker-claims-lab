"""Claim sheets render cleanly on GitHub.

GitHub runs Markdown before maths: inside ``$...$`` and ``$$...$$`` it eats
the backslash of ``\\,`` and ``\\;`` and escapes ``<`` and ``>`` twice. Display
maths therefore goes in ```math fences (left untouched), and inline maths
uses ``\\lt`` / ``\\gt``.
"""

import re

import pytest

from poker_claims_lab.claims import load_claims
from poker_claims_lab.render import BEGIN, END

CLAIMS = load_claims()


def prose(body: str) -> str:
    """The body without fenced blocks (code, math, mermaid)."""
    return re.sub(r"^```.*?^```", "", body, flags=re.S | re.M)


@pytest.mark.parametrize("claim", CLAIMS, ids=lambda c: c.id)
def test_no_dollar_display_blocks(claim):
    assert "$$" not in prose(claim.body), "use a ```math fence for display maths"


@pytest.mark.parametrize("claim", CLAIMS, ids=lambda c: c.id)
def test_inline_math_is_github_safe(claim):
    for segment in re.findall(r"(?<![\\$])\$(?!\$)([^$\n]+?)\$", prose(claim.body)):
        for bad in ("<", ">", "\\,", "\\;", "\\!", "\\{", "\\}", "\\%", "*", "}_"):
            assert bad not in segment, f"{bad!r} in inline maths ${segment}$"


@pytest.mark.parametrize("claim", CLAIMS, ids=lambda c: c.id)
def test_sheet_has_generated_header_and_sections(claim):
    assert claim.body.startswith(BEGIN) and END in claim.body
    for heading in ("## 💡 In one minute", "## ⚖️ Verdict", "## 🔁 Reproduce"):
        assert heading in claim.body, f"missing section {heading!r}"


VERDICT_BOX = {
    "open": "[!NOTE]",
    "conditional": "[!WARNING]",
    "counterexample": "[!CAUTION]",
    "refuted": "[!CAUTION]",
    "supported": "[!TIP]",
}


@pytest.mark.parametrize("claim", CLAIMS, ids=lambda c: c.id)
def test_verdict_box_matches_status(claim):
    verdict = claim.body.split("## ⚖️ Verdict", 1)[1].split("\n## ", 1)[0]
    assert VERDICT_BOX[claim.status] in verdict
