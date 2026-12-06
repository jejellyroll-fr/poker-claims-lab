import re

import pytest

from poker_claims_lab.claims import OUTCOMES, load_claims, parse_claim, repo_root, validate

ROOT = repo_root()
CLAIMS = load_claims(ROOT / "claims")
EXPECTED = {
    "EV-001": "contradicted",
    "EV-002": "contradicted",
    "EV-003": "contradicted",
    "EQ-001": "not-assessed",
    "GTO-001": "conditional",
    "GTO-002": "conditional",
    "GTO-003": "conditional",
    "EXP-001": "contradicted",
    "EXP-002": "contradicted",
    "STAT-001": "not-assessed",
    "STAT-002": "conditional",
    "STAT-003": "contradicted",
    "STAT-004": "not-assessed",
    "STAT-005": "not-assessed",
    "HEUR-001": "not-assessed",
    "ICM-001": "conditional",
    "COMPLEX-001": "contradicted",
}


def test_corpus_is_complete():
    assert {c.id: c.outcome for c in CLAIMS} == EXPECTED


@pytest.mark.parametrize("claim", CLAIMS, ids=lambda c: c.id)
def test_sheet_is_valid(claim):
    assert validate(claim, ROOT) == []


def test_references_are_defined():
    table = (ROOT / "docs" / "REFERENCES.md").read_text(encoding="utf-8")
    keys = set(re.findall(r"^\| `([a-z0-9]+)` \|", table, flags=re.M))
    used = {ref for c in CLAIMS for ref in c.references}
    assert used <= keys


def test_template_parses():
    template = parse_claim((ROOT / "docs" / "CLAIM_TEMPLATE.md").read_text(encoding="utf-8"))
    assert template.outcome in OUTCOMES
    assert validate(template) == []


def test_rejects_missing_front_matter():
    from poker_claims_lab.claims import ClaimFormatError

    with pytest.raises(ClaimFormatError):
        parse_claim("# no front matter")


def test_rejects_an_old_schema_sheet():
    from poker_claims_lab.claims import ClaimFormatError

    text = (ROOT / "claims" / "EV-001.md").read_text(encoding="utf-8")
    with pytest.raises(ClaimFormatError):
        parse_claim(text.replace("schema = 2", "schema = 1"))


def test_rejects_unknown_outcome():
    text = (ROOT / "claims" / "EV-001.md").read_text(encoding="utf-8")
    bad = parse_claim(text.replace('outcome = "contradicted"', 'outcome = "obviously-true"'))
    assert any("outcome" in p for p in validate(bad))


def test_rejects_an_outcome_without_evidence_type():
    text = (ROOT / "claims" / "EV-001.md").read_text(encoding="utf-8")
    bad = parse_claim(re.sub(r"evidence_types = \[.*?\n\]", "evidence_types = []", text, count=1, flags=re.S))
    assert any("at least one evidence type" in p for p in validate(bad))
