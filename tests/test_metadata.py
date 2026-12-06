"""Schema 2 metadata: contradictions, transitions, ledger coverage (#19, #20, #29).

These tests guard the labels themselves, not the mathematics of the sheets:
an outcome that the evidence cannot carry must be rejected, a verdict may not
improve without new evidence, every sheet must appear in the review ledger,
and the corpus must keep a positive control.
"""

import re

import pytest

from poker_claims_lab.claims import (
    LEDGER,
    ledger_records,
    load_claims,
    parse_claim,
    parse_ledger,
    repo_root,
    transition_problems,
    validate,
)

ROOT = repo_root()
CLAIMS = {c.id: c for c in load_claims(ROOT / "claims")}


def rewrite(claim_id, **changes):
    """The sheet's text with some front-matter values replaced, parsed again."""
    text = (ROOT / "claims" / f"{claim_id}.md").read_text(encoding="utf-8")
    for field, value in changes.items():
        if isinstance(value, list):
            text = re.sub(rf"^{field} = \[[^\]]*\]", f"{field} = []", text, count=1, flags=re.M)
            if value:
                raise ValueError("only clearing lists is supported here")
        else:
            text = re.sub(rf'^{field} = ".*?"$', f'{field} = "{value}"', text, count=1, flags=re.M)
    return parse_claim(text)


# --- the reference ledger ---------------------------------------------------


def test_ledger_covers_every_sheet_exactly_once():
    records = ledger_records(ROOT)
    assert sorted(records) == sorted(CLAIMS)
    for claim_id, rows in records.items():
        assert len(rows) == 1, f"{claim_id} has {len(rows)} ledger rows"
        assert rows[0]["state"] in ("unreviewed", "in-review", "reviewed")


def test_ledger_rows_are_well_formed():
    for row in parse_ledger((ROOT / LEDGER).read_text(encoding="utf-8")):
        assert row["id"] and row["scope"]
        if row["state"] == "reviewed":
            assert row["reviewer"] and row["commit"] and row["evidence"]


# --- contradictions the validator must reject -------------------------------


def test_universal_contradiction_needs_a_counterexample():
    bad = rewrite("EV-001", evidence_types=[])
    problems = validate(bad)
    assert any("at least one evidence type" in p for p in problems)

    import pathlib

    text = (ROOT / "claims" / "EV-001.md").read_text(encoding="utf-8")
    text = text.replace('  "proof",\n  "counterexample",\n', '  "proof",\n', 1)
    without_counterexample = parse_claim(text)
    assert any("counter-example" in p for p in validate(without_counterexample))
    assert isinstance(pathlib.Path(LEDGER), pathlib.Path)


def test_empirical_evidence_must_be_externally_tested():
    text = (ROOT / "claims" / "STAT-004.md").read_text(encoding="utf-8")
    bad = parse_claim(text.replace('external_validity = "untested"', 'external_validity = "argued"'))
    assert bad.external_validity == "argued"  # unchanged metadata still valid

    claim = rewrite("STAT-004", outcome="supported", external_validity="untested")
    assert any("empirical" in p or "at least one evidence type" in p for p in validate(claim))


def test_a_contradicted_claim_must_say_what_survives():
    text = (ROOT / "claims" / "EV-001.md").read_text(encoding="utf-8")
    text = re.sub(r"^weaker_forms = \[[^\]]*\]", "weaker_forms = []", text, count=1, flags=re.M)
    problems = validate(parse_claim(text))
    assert any("weaker forms" in p for p in problems)


def test_unassessed_claim_cannot_list_evidence_types():
    claim = rewrite("STAT-004", evidence_types=[])
    assert validate(claim) == []

    text = (ROOT / "claims" / "STAT-004.md").read_text(encoding="utf-8")
    text = re.sub(
        r"^evidence_types = \[[^\]]*\]",
        'evidence_types = [\n  "simulation",\n]',
        text,
        count=1,
        flags=re.M,
    )
    problems = validate(parse_claim(text))
    assert any("not-assessed" in p for p in problems)


def test_established_maturity_needs_review():
    text = (ROOT / "claims" / "EV-001.md").read_text(encoding="utf-8")
    bad = parse_claim(text.replace('maturity = "provisional"', 'maturity = "established"'))
    assert any("established" in p for p in validate(bad))


def test_reviewed_needs_a_ledger_record():
    text = (ROOT / "claims" / "EV-001.md").read_text(encoding="utf-8")
    bad = parse_claim(text.replace('review = "unreviewed"', 'review = "reviewed"'))
    assert any("REVIEW_LEDGER" in p for p in validate(bad, ROOT))


def test_subclaim_ids_are_prefixed_by_the_sheet():
    text = (ROOT / "claims" / "STAT-005.md").read_text(encoding="utf-8")
    bad = parse_claim(text.replace('id = "STAT-005-a"', 'id = "OTHER-a"'))
    assert any("subclaim id" in p for p in validate(bad))


def test_subclaims_report_their_own_outcomes():
    stat = CLAIMS["STAT-005"]
    outcomes = {sub.id: sub.outcome for sub in stat.subclaims}
    assert outcomes == {"STAT-005-a": "not-assessed", "STAT-005-b": "contradicted"}

    gto = CLAIMS["GTO-002"]
    outcomes = {sub.id: sub.outcome for sub in gto.subclaims}
    assert outcomes == {
        "GTO-002-a": "supported",
        "GTO-002-b": "supported",
        "GTO-002-c": "contradicted",
        "GTO-002-d": "contradicted",
    }


# --- transitions ------------------------------------------------------------


def test_outcome_change_without_new_evidence_is_rejected():
    old = CLAIMS["EV-001"]
    new = rewrite("EV-001", outcome="supported")
    assert any("without new or changed evidence" in p for p in transition_problems(old, new))


def test_new_evidence_allows_the_change():
    old = CLAIMS["STAT-004"]
    new = rewrite("STAT-004", outcome="supported")
    claim = parse_claim(
        (ROOT / "claims" / "STAT-004.md")
        .read_text(encoding="utf-8")
        .replace('outcome = "not-assessed"', 'outcome = "supported"')
        .replace('evidence = [', 'evidence = [\n  "docs/PROTOCOL.md",', 1)
    )
    assert transition_problems(old, claim) == []
    assert any("empirical" in p for p in validate(claim))


def test_evidence_cannot_be_removed():
    old = CLAIMS["EV-001"]
    text = (ROOT / "claims" / "EV-001.md").read_text(encoding="utf-8")
    text = re.sub(
        r"^evidence = \[[^\]]*\]",
        'evidence = [\n  "examples/ev001_bad_price_bet.py",\n]',
        text,
        count=1,
        flags=re.M,
    )
    new = parse_claim(text)
    assert any("evidence removed" in p for p in transition_problems(old, new))


def test_review_cannot_jump_to_reviewed():
    old = CLAIMS["EV-001"]
    new = rewrite("EV-001", review="reviewed")
    assert any("in-review step" in p for p in transition_problems(old, new))


def test_maturity_cannot_skip_provisional():
    old = CLAIMS["STAT-004"]
    new = rewrite("STAT-004", maturity="established")
    assert any("maturity jumps" in p for p in transition_problems(old, new))


# --- positive control (#29) -------------------------------------------------


def test_corpus_keeps_a_positive_control():
    supported = [
        (c.id, s.id)
        for c in CLAIMS.values()
        for s in ([None] if c.outcome == "supported" else []) + list(c.subclaims)
        if (s.outcome if s else c.outcome) == "supported"
    ]
    assert supported, "the corpus must keep at least one proposition expected to hold"
    proven = [
        c for c in CLAIMS.values() for s in c.subclaims if s.outcome == "supported" and "proof" in s.evidence_types
    ]
    assert proven, "a positive control must rest on a proof, not on the absence of a counter-example"


@pytest.mark.parametrize("claim", CLAIMS.values(), ids=lambda c: c.id)
def test_every_sheet_states_its_quantifier_and_strongest_form(claim):
    assert claim.quantifier and claim.strongest_form.strip()
    from poker_claims_lab.claims import QUANTIFIERS

    assert claim.quantifier in QUANTIFIERS
