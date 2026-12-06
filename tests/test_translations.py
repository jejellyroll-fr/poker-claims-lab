"""French versions of the claim sheets (claims/fr/) stay in step with the English ones."""

import shutil

import pytest

from poker_claims_lab.claims import repo_root
from poker_claims_lab.render import (
    fingerprint,
    render_all,
    stale_files,
    translation_problems,
)

ROOT = repo_root()


def test_repository_translations_are_complete_and_current():
    assert translation_problems(ROOT) == []
    assert stale_files(ROOT) == []


def test_fingerprint_ignores_the_generated_header():
    text = (ROOT / "claims" / "EV-001.md").read_text(encoding="utf-8")
    start = text.index("<!-- BEGIN GENERATED HEADER")
    stop = text.index("<!-- END GENERATED HEADER -->") + len("<!-- END GENERATED HEADER -->")
    without_header = text[:start] + text[stop:]
    assert fingerprint(text) == fingerprint(without_header)


def test_fingerprint_changes_with_the_body_and_the_front_matter():
    text = (ROOT / "claims" / "EV-001.md").read_text(encoding="utf-8")
    assert fingerprint(text) != fingerprint(text + "\nOne more sentence.\n")
    assert fingerprint(text) != fingerprint(text.replace('outcome = "contradicted"', 'outcome = "not-assessed"'))


@pytest.fixture
def repo(tmp_path):
    """A throw-away copy of the parts of the repository that render reads."""
    (tmp_path / "docs").mkdir()
    shutil.copy(ROOT / "docs" / "REFERENCES.md", tmp_path / "docs" / "REFERENCES.md")
    shutil.copytree(ROOT / "claims", tmp_path / "claims")
    return tmp_path


def test_edited_english_sheet_is_reported(repo):
    path = repo / "claims" / "EV-001.md"
    path.write_text(path.read_text(encoding="utf-8") + "\nA new paragraph.\n", encoding="utf-8")
    problems = translation_problems(repo)
    assert len(problems) == 1
    assert "EV-001.md: the English sheet changed" in problems[0]
    assert fingerprint(path.read_text(encoding="utf-8")) in problems[0]


def test_missing_translation_and_wrong_assumption_count_are_reported(repo):
    (repo / "claims" / "fr" / "EV-002.md").unlink()
    fr = repo / "claims" / "fr" / "EV-001.md"
    text = fr.read_text(encoding="utf-8")
    fr.write_text(text.replace("assumptions = [\n", 'assumptions = [\n  "Une hypothèse en trop.",\n', 1), encoding="utf-8")
    problems = translation_problems(repo)
    assert any("EV-002: no French version" in p for p in problems)
    assert any("EV-001.md: 4 assumptions, the English sheet has 3" in p for p in problems)


def test_render_updates_french_header_when_the_outcome_changes(repo):
    path = repo / "claims" / "EV-001.md"
    path.write_text(path.read_text(encoding="utf-8").replace('outcome = "contradicted"', 'outcome = "not-assessed"'), encoding="utf-8")
    changed = {p.relative_to(repo).as_posix() for p in render_all(repo)}
    assert {"claims/EV-001.md", "claims/fr/EV-001.md", "claims/fr/README.md"} <= changed
    fr = (repo / "claims" / "fr" / "EV-001.md").read_text(encoding="utf-8")
    assert "verdict-Non" in fr and "⚪ **Non évalué**" in fr
    assert stale_files(repo) == []


def test_english_and_french_headers_link_to_each_other():
    en = (ROOT / "claims" / "GTO-002.md").read_text(encoding="utf-8")
    fr = (ROOT / "claims" / "fr" / "GTO-002.md").read_text(encoding="utf-8")
    assert "(fr/GTO-002.md)" in en
    assert "(../GTO-002.md)" in fr
