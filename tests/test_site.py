"""The generated site stays in step with the claim sheets and the Python code.

The site is built by ``scripts/build_site.py`` into a temporary directory.
These tests check the properties a reader depends on: every claim appears in
both languages, every link and anchor resolves, each page states its outcome
and review state, no page loads anything from another origin, and the three
teaching calculators compute exactly what the Python modules compute.
"""

from __future__ import annotations

import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from poker_claims_lab import ev, spots, stats
from poker_claims_lab.claims import load_claims, repo_root
from poker_claims_lab.render import parse_translation

ROOT = repo_root()
BUILD = ROOT / "scripts" / "build_site.py"
CLAIMS = load_claims(ROOT / "claims")
IDS = [claim.id for claim in CLAIMS]
HREF = re.compile(r'(?:href|src)="([^"]+)"')


@pytest.fixture(scope="session")
def site(tmp_path_factory) -> Path:
    out = tmp_path_factory.mktemp("site")
    result = subprocess.run(
        [sys.executable, str(BUILD), "--out", str(out)],
        capture_output=True,
        text=True,
        timeout=180,
    )
    assert result.returncode == 0, result.stderr
    return out


def pages(site: Path) -> list[Path]:
    return sorted(site.rglob("*.html"))


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_site_builds_with_claim_pages_and_docs(site):
    files = pages(site)
    assert len(files) >= 2 * len(IDS) + 6
    assert (site / "assets" / "calc.js").exists()
    assert (site / "assets" / "fixtures.json").exists()
    for name in ("index.html", "en/index.html", "fr/index.html", "en/glossary.html",
                 "fr/glossaire.html", "en/protocol.html", "en/review-ledger.html"):
        assert (site / name).exists(), name


@pytest.mark.parametrize("claim_id", IDS)
def test_every_claim_appears_in_both_languages(site, claim_id):
    for lang, folder in (("en", "en"), ("fr", "fr")):
        path = site / folder / f"{claim_id}.html"
        assert path.exists(), f"{claim_id} missing in {lang}"
        text = read(path)
        assert f'<html lang="{lang}">' in text
        assert claim_id in text
        main = text.split("<main", 1)[1].split("</main>", 1)[0]
        assert len(main) > 1500, f"{claim_id} ({lang}) looks empty"


@pytest.mark.parametrize("lang", ["en", "fr"])
def test_index_lists_every_claim(site, lang):
    text = read(site / lang / "index.html")
    for claim_id in IDS:
        assert f'href="{claim_id}.html"' in text, claim_id
    assert text.count('class="chip ') >= len(IDS)


@pytest.mark.parametrize("claim_id", IDS)
def test_claim_page_states_outcome_and_review(site, claim_id):
    claim = next(c for c in CLAIMS if c.id == claim_id)
    text = read(site / "en" / f"{claim_id}.html")
    assert claim.outcome.replace("-", " ") in text.lower()
    for word in ("Independent review", "Evidence type", "Maturity", "Model validity", "External validity", "Scope"):
        assert word in text, (claim_id, word)
    assert "review-ledger.html" in text
    assert "issues/new/choose" in text


def test_protocol_links_point_at_published_pages(site):
    """Every document the protocol sends a reader to is built as a page."""
    protocol = read(site / "en" / "protocol.html")
    assert 'href="data-contract.html"' in protocol
    assert 'href="preregistrations/index.html"' in protocol
    contract = read(site / "en" / "data-contract.html")
    assert "data contract" in contract.lower()
    index = read(site / "en" / "preregistrations" / "index.html")
    for path in sorted((ROOT / "docs" / "preregistrations").glob("*.md")):
        assert (site / "en" / "preregistrations" / f"{path.stem}.html").exists(), path
        assert f'href="{path.stem}.html"' in index, path


def test_the_only_link_left_as_text_is_the_external_tool(tmp_path):
    """Code and templates link to GitHub; only a path outside the repo is text."""
    result = subprocess.run(
        [sys.executable, str(BUILD), "--out", str(tmp_path / "site")],
        capture_output=True,
        text=True,
        timeout=180,
    )
    assert result.returncode == 0, result.stderr
    warnings = [line for line in result.stderr.splitlines() if line.startswith("warning:")]
    assert len(warnings) == 1, warnings
    assert "data/pokereval" in warnings[0]
    contract = read(tmp_path / "site" / "en" / "data-contract.html")
    assert "blob/main/src/poker_claims_lab/spots.py" in contract


def test_relative_links_and_anchors_resolve(site):
    problems = []
    for page in pages(site):
        text = read(page)
        for target in HREF.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "data:")):
                continue
            path, _, anchor = target.partition("#")
            dest = (page.parent / path).resolve() if path else page
            if not dest.exists():
                problems.append(f"{page.relative_to(site)} -> {target} (missing file)")
                continue
            if anchor:
                body = read(dest)
                if f'id="{anchor}"' not in body:
                    problems.append(f"{page.relative_to(site)} -> {target} (missing anchor)")
    assert problems == [], "\n".join(problems[:20])


def test_no_page_loads_a_remote_script_or_stylesheet(site):
    remote = re.compile(r'<(?:script|link|img)\b[^>]*(?:src|href)="https?://', re.I)
    offenders = [str(p.relative_to(site)) for p in pages(site) if remote.search(read(p))]
    assert offenders == []
    for page in pages(site):
        assert "shields.io" not in read(page)


def test_styles_and_scripts_are_inline_or_local(site):
    for page in pages(site):
        text = read(page)
        for tag in re.findall(r"<(?:script|link)\b[^>]*>", text):
            assert 'src="http' not in tag and 'href="http' not in tag


Z_975 = 1.959963984540054  # published 97.5 % quantile of the standard normal


def test_fixtures_match_independent_formulas(site):
    data = json.loads(read(site / "assets" / "fixtures.json"))
    for case in data["ev003"]["cases"]:
        p, b, e = case["pot"], case["bet"], case["equity"]
        assert case["expected"]["bet_gain"] == pytest.approx((2 * e - 1) * b, rel=1e-12, abs=1e-12)
        assert case["expected"]["call_gain"] == pytest.approx((1 - e) * (p + 2 * b) - b, rel=1e-12, abs=1e-12)
        assert case["expected"]["lower"] == pytest.approx(0.5, rel=1e-12)
        assert case["expected"]["upper"] == pytest.approx((p + b) / (p + 2 * b), rel=1e-12)
    for case in data["stat005"]["cases"]:
        f, loss, share, hours = case["frequency"], case["loss"], case["recoverable"], case["hours"]
        assert case["expected"]["impact"] == pytest.approx(f * loss, rel=1e-12, abs=1e-12)
        assert case["expected"]["priority"] == pytest.approx(f * loss * share / hours, rel=1e-12, abs=1e-12)
    for case in data["stat002"]["cases"]:
        half = Z_975 * case["sd"] / math.sqrt(case["hands"] / 100)
        assert case["expected"]["half_width"] == pytest.approx(half, rel=1e-12)
        assert case["expected"]["low"] == pytest.approx(case["winrate"] - half, rel=1e-12)
        assert case["expected"]["high"] == pytest.approx(case["winrate"] + half, rel=1e-12)
    for case in data["stat002"]["hands_for_margin"]:
        assert case["hands"] == math.ceil(100 * (Z_975 * case["sd"] / case["margin"]) ** 2)


def test_fixtures_use_the_project_modules():
    """The numbers in fixtures.json must come from the same modules as the sheets."""
    case = {"pot": 100.0, "bet": 100 / 3, "equity": 0.7}
    assert ev.value_bet_gain(case["equity"], case["pot"], case["bet"]) == pytest.approx(
        (2 * case["equity"] - 1) * case["bet"]
    )
    spot = spots.Spot("toy", 20.0, 0.1, 0.8, 2.0)
    assert spot.impact_bb100 == pytest.approx(20.0 * 0.1)
    assert stats.hands_for_margin(100.0, 1.0) == 3_841_459


def test_javascript_calculators_match_the_python_fixtures(site):
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed; the JavaScript calculators were not executed")
    harness = (
        "const Calc = require(process.argv[1]);"
        "const fx = require(process.argv[2]);"
        "const failures = Calc.checkFixtures(fx);"
        "if (failures.length) { console.error(failures.join('\\n')); process.exit(1); }"
        "const r = Calc.stat002(5, 100, 50000);"
        "if (Math.abs(r.high - 13.8) > 0.05) { console.error('stat002 drift ' + r.high); process.exit(1); }"
        "console.log('calculators match');"
    )
    result = subprocess.run(
        [node, "-e", harness, str(site / "assets" / "calc.js"), str(site / "assets" / "fixtures.json")],
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0, result.stderr
    assert "calculators match" in result.stdout


@pytest.mark.parametrize("claim_id", ["EV-003", "STAT-005", "STAT-002"])
@pytest.mark.parametrize("lang", ["en", "fr"])
def test_calculators_are_present_and_labelled_illustrative(site, claim_id, lang):
    text = read(site / lang / f"{claim_id}.html")
    assert 'class="calc"' in text
    assert "illustratif" in text.lower() or "illustrative" in text.lower()
    assert "decision assistance" in text or "aide à la décision" in text
    fields = re.findall(r'<input id="([^"]+)"[^>]*aria-describedby="([^"]+)"', text)
    assert len(fields) >= 3
    for field_id, described in fields:
        assert f'<label for="{field_id}">' in text
        assert f'id="{described}"' in text


def test_calculators_only_on_their_own_pages(site):
    for claim_id in IDS:
        text = read(site / "en" / f"{claim_id}.html")
        if claim_id in ("EV-003", "STAT-005", "STAT-002"):
            assert 'src="../assets/calc.js"' in text
        else:
            assert 'class="calc"' not in text


def test_no_unrendered_markdown(site):
    for page in pages(site):
        text = read(page)
        body = text.split("<main", 1)[1].split("</main>", 1)[0]
        assert "**" not in body, page
        assert "](" not in body, page
        assert "$$" not in body, page
        assert "```" not in body, page


def test_tables_have_headers_and_charts_have_a_text_alternative(site):
    for page in pages(site):
        body = read(page).split("<main", 1)[1].split("</main>", 1)[0]
        for table in re.findall(r"<table>.*?</table>", body, re.S):
            assert "<th" in table, page
        if "xychart-beta" in body:
            # The raw chart source only appears inside a <details>; the data is a table.
            assert "Chart data" in body or "Données du graphique" in body


def test_maths_is_readable_text_not_a_script(site):
    for page in pages(site):
        text = read(page)
        assert "mathjax" not in text.lower()
        assert "katex" not in text.lower()
    for claim_id in ("EV-003", "GTO-002", "STAT-002"):
        text = read(site / "en" / f"{claim_id}.html")
        assert '<pre class="math"' in text or 'class="math"' in text
        assert "\\underbrace" not in text.split("<pre class=\"math\"")[0]


def test_pages_have_language_and_skip_link(site):
    for page in pages(site):
        text = read(page)
        lang = "fr" if "/fr/" in str(page) else "en"
        assert f'<html lang="{lang}">' in text, page
        assert 'class="skip"' in text, page


@pytest.mark.parametrize("claim_id", IDS)
def test_french_pages_use_the_translated_text(site, claim_id):
    path = ROOT / "claims" / "fr" / f"{claim_id}.md"
    translation = parse_translation(path.read_text(encoding="utf-8"), path)
    import html as html_mod

    text = html_mod.unescape(read(site / "fr" / f"{claim_id}.html"))
    assert translation.title in text
    assert translation.strongest_form in text


def test_repeated_builds_are_identical(tmp_path):
    first, second = tmp_path / "a", tmp_path / "b"
    for out in (first, second):
        result = subprocess.run(
            [sys.executable, str(BUILD), "--out", str(out)],
            capture_output=True,
            text=True,
            timeout=180,
        )
        assert result.returncode == 0, result.stderr
    left = {p.relative_to(first).as_posix(): p.read_bytes() for p in first.rglob("*") if p.is_file()}
    right = {p.relative_to(second).as_posix(): p.read_bytes() for p in second.rglob("*") if p.is_file()}
    assert left.keys() == right.keys()
    changed = [name for name in left if left[name] != right[name]]
    assert changed == []
