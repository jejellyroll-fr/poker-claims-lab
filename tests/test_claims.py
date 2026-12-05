import re

import pytest

from poker_claims_lab.claims import ClaimFormatError, STATUSES, load_claims, parse_claim, repo_root, validate

ROOT = repo_root()
CLAIMS = load_claims(ROOT / "claims")
EXPECTED = {
    "EV-001": "counterexample",
    "EV-002": "counterexample",
    "EV-003": "counterexample",
    "EQ-001": "open",
    "GTO-001": "conditional",
    "GTO-002": "conditional",
    "GTO-003": "conditional",
    "EXP-001": "counterexample",
    "STAT-001": "open",
    "STAT-002": "conditional",
    "STAT-003": "counterexample",
    "STAT-004": "open",
    "STAT-005": "open",
    "HEUR-001": "open",
    "ICM-001": "conditional",
    "COMPLEX-001": "counterexample",
}


def test_corpus_is_complete():
    assert {c.id: c.status for c in CLAIMS} == EXPECTED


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
    assert template.status in STATUSES


def test_rejects_missing_front_matter():
    with pytest.raises(ClaimFormatError):
        parse_claim("# no front matter")


def test_rejects_unknown_status():
    text = (ROOT / "claims" / "EV-001.md").read_text(encoding="utf-8")
    bad = parse_claim(text.replace('status = "counterexample"', 'status = "obviously-true"'))
    assert any("status" in p for p in validate(bad))


def test_rejects_unsupported_verdict():
    text = (ROOT / "claims" / "EV-001.md").read_text(encoding="utf-8")
    bad = parse_claim(re.sub(r"evidence = \[.*\]", "evidence = []", text))
    assert any("evidence" in p for p in validate(bad))
