"""The glossaries (docs/GLOSSARY.md, docs/GLOSSAIRE.md) and the links to them."""

import re

import pytest

from poker_claims_lab.claims import repo_root
from poker_claims_lab.glossary import (
    GLOSSARY,
    TERM_IDS,
    glossary_anchors,
    glossary_problems,
    link_terms,
    linked_files,
    strip_glossary_links,
    unlinked_terms,
)
from poker_claims_lab.render import fingerprint

ROOT = repo_root()
EN, FR = ROOT / GLOSSARY["en"], ROOT / GLOSSARY["fr"]


def test_repository_is_consistent():
    """Both glossaries cover every notion, and every mention in the sheets is linked."""
    assert glossary_problems(ROOT) == []


def test_both_glossaries_have_the_same_entries_in_the_same_order():
    assert glossary_anchors(EN) == glossary_anchors(FR)
    # TERMS is ordered for matching (longer notions first), not for reading
    assert sorted(a for a in glossary_anchors(EN) if not a.startswith("section-")) == sorted(TERM_IDS)


@pytest.mark.parametrize("path", [EN, FR], ids=lambda p: p.name)
def test_internal_links_point_to_existing_anchors(path):
    text = path.read_text(encoding="utf-8")
    anchors = set(glossary_anchors(path))
    for target in re.findall(r"\]\(#([^)]+)\)", text):
        assert target in anchors, f"#{target} has no <a id> in {path.name}"


@pytest.mark.parametrize("path", [EN, FR], ids=lambda p: p.name)
def test_every_entry_has_a_heading_and_text(path):
    text = path.read_text(encoding="utf-8")
    for anchor in TERM_IDS:
        entry = re.search(rf'<a id="{anchor}"></a>\n### (.+)\n\n(.+)', text)
        assert entry, f"entry {anchor} needs a ### heading right after its anchor, then text"


def test_every_sheet_links_to_the_glossary():
    for path, _ in linked_files(ROOT).items():
        assert re.search(r"GLOSS(?:ARY|AIRE)\.md#", path.read_text(encoding="utf-8")), path


# --------------------------------------------------------------------------
# The linker
# --------------------------------------------------------------------------

SAMPLE = """<!-- END GENERATED HEADER -->

## 💡 Variance in one minute

> [!TIP]
> Variance is large, and the variance of a total grows.

| word | meaning |
| --- | --- |
| **equity** | your share of the pot |
| **standard deviation** | the square root of the variance |

Equity matters. Here is maths $\\operatorname{Var}(X)$ with variance in `code: variance`
and [a link about variance](https://example.org/variance).

```math
\\text{variance} = \\sigma^2
```
"""


def test_link_terms_links_first_prose_mention_and_prefers_definitions():
    text, ids = link_terms(SAMPLE, "en", "../docs/GLOSSARY.md")
    assert ids == ["equity", "variance", "standard-deviation", "square-root-law"]
    # the heading is left alone, the first prose mention is linked
    assert "## 💡 Variance in one minute" in text
    assert "> [Variance](../docs/GLOSSARY.md#variance) is large, and the variance of a total" in text
    # a definition row wins over an earlier mention, and keeps its bold inside the link
    assert "| [**equity**](../docs/GLOSSARY.md#equity) |" in text
    assert "| [**standard deviation**](../docs/GLOSSARY.md#standard-deviation) |" in text
    assert "\nEquity matters." in text
    # maths, code, links and fenced blocks are untouched
    assert "`code: variance`" in text and "[a link about variance](https://example.org/variance)" in text
    assert "\\text{variance} = \\sigma^2" in text


def test_link_terms_is_idempotent_and_reversible():
    once, _ = link_terms(SAMPLE, "en", "../docs/GLOSSARY.md")
    twice, ids = link_terms(once, "en", "../docs/GLOSSARY.md")
    assert twice == once and ids == []
    assert strip_glossary_links(once) == SAMPLE


def test_unlinked_terms_reports_mentions():
    assert unlinked_terms(SAMPLE, "en") == ["equity", "variance", "standard-deviation", "square-root-law"]
    linked, _ = link_terms(SAMPLE, "en", "../docs/GLOSSARY.md")
    assert unlinked_terms(linked, "en") == []


def test_french_patterns():
    text = "<!-- END GENERATED HEADER -->\n\nLa variance s'équilibre sur le long terme ; l'équilibre de Nash aussi.\n"
    linked, ids = link_terms(text, "fr", "../../docs/GLOSSAIRE.md")
    assert ids == ["variance", "law-of-large-numbers", "nash-equilibrium"]
    assert "s'équilibre sur" in linked  # a verb, not a Nash equilibrium
    assert "l'[équilibre de Nash](../../docs/GLOSSAIRE.md#nash-equilibrium)" in linked


def test_icm_is_not_independence():
    text = "<!-- END GENERATED HEADER -->\n\nThe Independent Chip Model assumes independent hands.\n"
    linked, ids = link_terms(text, "en", "GLOSSARY.md")
    assert "[Independent Chip Model](GLOSSARY.md#icm)" in linked
    assert "[independent](GLOSSARY.md#independence) hands" in linked


def test_glossary_links_do_not_change_the_translation_fingerprint():
    text = (ROOT / "claims" / "EV-001.md").read_text(encoding="utf-8")
    assert fingerprint(text) == fingerprint(strip_glossary_links(text))


def test_indented_fences_are_protected():
    text = (
        "<!-- END GENERATED HEADER -->\n\n1. A list item about equity.\n\n"
        "   ```mermaid\n   flowchart LR\n       A[\"the opponent's range\"]\n   ```\n"
    )
    linked, ids = link_terms(text, "en", "GLOSSARY.md")
    assert ids == ["equity"]
    assert "A[\"the opponent's range\"]" in linked
