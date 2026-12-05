"""Automated part of the editorial review (docs/EDITORIAL_POLICY.md).

These checks only catch the obvious: links to video and social-media
platforms, and wordings that assert how common a claim is. They cannot
recognise a name or a paraphrased quote; the human checklist in the
pull-request template covers that.
"""

import re

import pytest

from poker_claims_lab.claims import repo_root

ROOT = repo_root()
PUBLIC = sorted(
    p
    for pattern in ("*.md", "claims/*.md", "claims/fr/*.md", "docs/*.md", "examples/*.py", ".github/**/*.md", ".github/**/*.yml")
    for p in ROOT.glob(pattern)
)
POLICY = ROOT / "docs" / "EDITORIAL_POLICY.md"
# Platforms where teaching content is published: a link to one of them almost
# always identifies a teaching source.
PLATFORMS = re.compile(
    r"https?://(?:[\w-]+\.)*(?:youtube\.com|youtu\.be|twitch\.tv|tiktok\.com|instagram\.com|facebook\.com|"
    r"patreon\.com|twitter\.com|x\.com|discord\.gg|discord\.com|podcasts\.apple\.com|spotify\.com|vimeo\.com)\b",
    re.I,
)
# Prevalence wordings the policy replaced; they assert something unmeasured.
PREVALENCE = re.compile(
    r"strongest common (form|wording)|claims that circulate|forme courante la plus forte|affirmations qui circulent",
    re.I,
)


def test_public_files_found():
    assert len(PUBLIC) > 20
    assert POLICY in PUBLIC


@pytest.mark.parametrize("path", PUBLIC, ids=lambda p: str(p.relative_to(ROOT)))
def test_no_links_to_teaching_platforms(path):
    assert not PLATFORMS.search(path.read_text(encoding="utf-8"))


@pytest.mark.parametrize("path", [p for p in PUBLIC if p != POLICY], ids=lambda p: str(p.relative_to(ROOT)))
def test_no_unmeasured_prevalence_wording(path):
    assert not PREVALENCE.search(path.read_text(encoding="utf-8"))


def test_detectors_work():
    assert PLATFORMS.search("see https://www.youtube.com/watch?v=abc")
    assert PLATFORMS.search("http://youtu.be/abc") and PLATFORMS.search("https://x.com/someone")
    assert not PLATFORMS.search("https://doi.org/10.1126/science.aay2400")
    assert not PLATFORMS.search("https://github.com/jejellyroll-fr/poker-eval")
    assert PREVALENCE.search("state it in its strongest common form")
    assert PREVALENCE.search("les affirmations qui circulent")


def test_pull_request_template_has_editorial_checklist():
    text = (ROOT / ".github" / "PULL_REQUEST_TEMPLATE.md").read_text(encoding="utf-8")
    assert "Editorial review" in text and "EDITORIAL_POLICY.md" in text
