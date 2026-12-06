"""Build a static, bilingual, accessible site from the canonical claim sheets.

    python scripts/build_site.py --out site

The generator is stdlib-only and reads the repository directly: the English
sheets in ``claims/``, their French translations in ``claims/fr/``, the two
glossaries, the protocol, the editorial policy, the benchmarks, the
references and the review ledger. Nothing is duplicated by hand, so a page
cannot contradict its sheet on the outcome, the evidence type or the review
state: those come from ``poker_claims_lab.claims`` and are rendered with
``poker_claims_lab.render.TEXT``, the same labels GitHub shows.

Every claim page carries the scope, outcome, evidence types, maturity,
model and external validity and review state, plus the assumptions, the
sub-hypotheses and links to the review ledger and the challenge issue forms.
Three pages embed small interactive calculators (EV-003, STAT-005, STAT-002)
whose formulas are in ``assets/calc.js`` and whose expected values come from
the Python modules themselves (``assets/fixtures.json``); the tests compare
the two, so a drifted formula is caught.

Markdown is converted by a small, documented subset converter: headings,
paragraphs, lists, tables, blockquotes (including GitHub alerts), fenced
blocks, ``<details>`` blocks and inline emphasis, code, links and maths.
Charts written in mermaid ``xychart-beta`` are turned into an HTML table and
flowcharts into an ordered list of steps, so no reader needs a diagram
renderer; the original source is kept in a collapsible block when it cannot
be parsed. Maths is written as readable text, not as a MathJax dependency.

Deployment is out of scope: this writes plain files and nothing else.
"""

from __future__ import annotations

import argparse
import html as html_mod
import json
import math
import posixpath
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from poker_claims_lab import ev, spots, stats  # noqa: E402
from poker_claims_lab.claims import (  # noqa: E402
    EVIDENCE_TYPES,
    EXTERNAL_VALIDITY,
    MATURITY_LEVELS,
    MODEL_VALIDITY,
    OUTCOMES,
    QUANTIFIERS,
    Claim,
    load_claims,
)
from poker_claims_lab.render import TEXT, _split, parse_translation  # noqa: E402

#: Repo-relative document sources and their output names, per language.
DOC_PAGES = {
    "docs/PROTOCOL.md": "protocol.html",
    "docs/EDITORIAL_POLICY.md": "editorial-policy.html",
    "docs/BENCHMARKS.md": "benchmarks.html",
    "docs/REFERENCES.md": "references.html",
    "docs/REVIEW_LEDGER.md": "review-ledger.html",
    "docs/PREREGISTRATION_TEMPLATE.md": "preregistration.html",
    "docs/CLAIM_TEMPLATE.md": "claim-template.html",
    "docs/DATA_CONTRACT.md": "data-contract.html",
}
#: Directory of registered study designs; ``protocol.html`` links to it.
PREREG_DIR = "docs/preregistrations"
GLOSSARY_PAGES = {"en": ("docs/GLOSSARY.md", "glossary.html"), "fr": ("docs/GLOSSAIRE.md", "glossaire.html")}

CHALLENGE_URL = "https://github.com/jejellyroll-fr/poker-claims-lab/issues/new/choose"
#: Repository files outside the documentation set are linked where they live.
REPO_BLOB_URL = "https://github.com/jejellyroll-fr/poker-claims-lab/blob/main"

CSS = """
:root { --ink:#111827; --soft:#4b5563; --line:#d1d5db; --bg:#ffffff; --tint:#f3f4f6;
        --good:#166534; --good-bg:#dcfce7; --bad:#991b1b; --bad-bg:#fee2e2;
        --warn:#92400e; --warn-bg:#fef3c7; --info:#1e40af; --info-bg:#dbeafe;
        --muted:#4b5563; --muted-bg:#e5e7eb; }
* { box-sizing: border-box; }
html { font-size: 100%; }
body { margin:0; background:var(--bg); color:var(--ink);
       font: 1rem/1.6 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }
a { color:#1d4ed8; text-underline-offset: .15em; }
a:hover, a:focus { text-decoration-thickness: .12em; }
.skip { position:absolute; left:-999px; top:0; background:#111827; color:#fff; padding:.5rem 1rem; z-index:9; }
.skip:focus { left:0; }
header.site { border-bottom:1px solid var(--line); background:var(--tint); }
header.site .inner, main, footer.site { max-width: 54rem; margin:0 auto; padding: .75rem 1rem; }
header.site nav { display:flex; flex-wrap:wrap; gap:.35rem 1rem; align-items:baseline; }
header.site nav .brand { font-weight:700; margin-right:auto; }
header.site nav a { text-decoration:none; }
header.site nav a:hover, header.site nav a:focus { text-decoration:underline; }
main { padding-top: 1.25rem; padding-bottom: 3rem; }
h1 { line-height:1.25; font-size: clamp(1.5rem, 4vw, 2.1rem); }
h2 { margin-top: 2.2rem; border-bottom:1px solid var(--line); padding-bottom:.2rem; }
h3, h4 { margin-top: 1.6rem; }
.chips { display:flex; flex-wrap:wrap; gap:.4rem; padding:0; margin:.75rem 0; list-style:none; }
.chip { border:1px solid var(--line); border-radius:999px; padding:.12rem .7rem; font-size:.85rem; background:var(--tint); }
.chip.good { background:var(--good-bg); border-color:var(--good); color:var(--good); }
.chip.bad { background:var(--bad-bg); border-color:var(--bad); color:var(--bad); }
.chip.warn { background:var(--warn-bg); border-color:var(--warn); color:var(--warn); }
.chip.info { background:var(--info-bg); border-color:var(--info); color:var(--info); }
.chip.muted { background:var(--muted-bg); border-color:var(--muted); color:var(--muted); }
.claim { font-size:1.1rem; font-style:italic; border-left:4px solid var(--info); margin:1rem 0; padding:.25rem 0 .25rem 1rem; }
table { border-collapse:collapse; width:100%; margin:1rem 0; font-size:.95rem; display:block; overflow-x:auto; }
caption { text-align:left; font-weight:600; padding-bottom:.35rem; }
th, td { border:1px solid var(--line); padding:.4rem .55rem; text-align:left; vertical-align:top; }
th { background:var(--tint); }
tbody tr:nth-child(even) { background:#fafafa; }
pre { background:var(--tint); border:1px solid var(--line); padding:.75rem; overflow-x:auto; border-radius:6px; }
code { background:var(--tint); padding:.05rem .25rem; border-radius:4px; font-size:.92em; }
pre code { background:none; padding:0; }
pre.math { font-family: ui-monospace, "SFMono-Regular", Consolas, monospace; white-space:pre-wrap; }
blockquote { margin:1rem 0; padding:.5rem 1rem; border-left:4px solid var(--line); color:var(--soft); background:#fafafa; }
.alert { border-left:4px solid; border-radius:6px; padding:.6rem 1rem; margin:1rem 0; }
.alert p { margin:.35rem 0; }
.alert.tip { border-color:var(--good); background:var(--good-bg); }
.alert.caution { border-color:var(--bad); background:var(--bad-bg); }
.alert.warning { border-color:var(--warn); background:var(--warn-bg); }
.alert.note { border-color:var(--info); background:var(--info-bg); }
.alert strong:first-child { text-transform:capitalize; }
details { border:1px solid var(--line); border-radius:6px; padding:.5rem .9rem; margin:1rem 0; background:#fcfcfc; }
summary { cursor:pointer; font-weight:600; }
.good { color:var(--good); }
.bad { color:var(--bad); }
.warn { color:var(--warn); }
.muted { color:var(--muted); }
.meta { display:grid; grid-template-columns: max-content 1fr; gap:.3rem 1rem; margin:1rem 0; font-size:.95rem; }
.meta dt { font-weight:600; }
.meta dd { margin:0; }
.calc { border:1px solid var(--line); border-radius:8px; padding:1rem; margin:1.5rem 0; background:#fcfcfc; }
.calc fieldset { border:0; padding:0; margin:0; display:grid; gap:.75rem 1rem;
                 grid-template-columns: repeat(auto-fit, minmax(13rem, 1fr)); }
.calc label { display:block; font-weight:600; font-size:.9rem; }
.calc input { width:100%; padding:.35rem .5rem; font:inherit; border:1px solid var(--line); border-radius:4px; }
.calc .formula { font-family: ui-monospace, Consolas, monospace; font-size:.85rem; color:var(--soft); }
.calc output { display:block; font-weight:700; }
.calc .result { margin-top:.9rem; display:grid; gap:.4rem; }
.calc .illustrative { font-size:.85rem; color:var(--soft); }
.calc .error { color:var(--bad); font-weight:600; }
nav.pager { display:flex; justify-content:space-between; gap:1rem; margin-top:2rem; border-top:1px solid var(--line); padding-top:.75rem; }
footer.site { border-top:1px solid var(--line); color:var(--soft); font-size:.85rem; background:var(--tint); }
ul.claims { list-style:none; padding:0; display:grid; gap:.6rem; }
ul.claims li { border:1px solid var(--line); border-radius:6px; padding:.5rem .75rem; }
ul.claims .title { font-weight:600; }
ul.claims .id { font-family: ui-monospace, Consolas, monospace; }
ol.diagram li, ul.diagram li { margin:.15rem 0; }
.visually-hidden { position:absolute; width:1px; height:1px; margin:-1px; padding:0; overflow:hidden;
                   clip:rect(0 0 0 0); white-space:nowrap; border:0; }
@media (prefers-color-scheme: dark) {
  :root { --ink:#f9fafb; --soft:#d1d5db; --line:#4b5563; --bg:#111827; --tint:#1f2937;
          --good:#86efac; --good-bg:#14351f; --bad:#fca5a5; --bad-bg:#3b1414;
          --warn:#fcd34d; --warn-bg:#3a2c0a; --info:#93c5fd; --info-bg:#152a4d;
          --muted:#d1d5db; --muted-bg:#374151; }
  body { background:var(--bg); color:var(--ink); }
  a { color:#93c5fd; }
  tbody tr:nth-child(even) { background:#182234; }
  details, .calc, blockquote { background:#182234; }
}
@media (max-width: 30rem) { .meta { grid-template-columns: 1fr; } }
"""

#: Labels that only exist in the site (the sheet vocabulary comes from render.TEXT).
SITE_TEXT = {
    "en": {
        "site": "poker-claims-lab",
        "claims": "All claims",
        "glossary": "Glossary",
        "protocol": "Protocol",
        "policy": "Editorial policy",
        "benchmarks": "Benchmarks",
        "references": "References",
        "ledger": "Review ledger",
        "preregistration": "Pre-registration template",
        "language": "Français",
        "skip": "Skip to content",
        "outcome": "Outcome",
        "review": "Independent review",
        "scope": "Scope",
        "method": "Method",
        "assumptions": "Assumptions",
        "evidence": "Evidence files",
        "references_word": "References",
        "model": "Model validity",
        "external": "External validity",
        "quantifier": "Quantifier",
        "strongest": "Strongest reasonable form",
        "weaker": "Weaker forms that survive",
        "subclaims": "Sub-hypotheses",
        "evidence_type": "Evidence type",
        "maturity": "Maturity",
        "challenge": "Challenge this verdict",
        "challenge_note": "Open an issue with evidence; the review ledger records every challenge.",
        "source": "Canonical sheet",
        "footer": "Generated from the claim sheets by scripts/build_site.py. Independent review status is shown on every page; none of the sheets is reviewed yet.",
        "calculators": "Teaching calculators",
        "calc_note": "Illustrative toy calculations. They reproduce the sheet's closed-form model with the numbers you type in; they are not validated empirical claims and must not be used as in-play decision assistance.",
        "calc_error": "The calculator's results do not match the Python reference values; the page is not trustworthy until this is fixed.",
        "calc_ok": "The calculator matches the Python reference values.",
        "results": "Result",
        "formula": "Formula",
        "disclaimer": "Illustrative, not evidence",
        "all_claims": "All claims",
        "previous": "Previous",
        "next": "Next",
        "outcome_legend": "What the outcomes mean",
        "no_translation": "English only",
        "data_table": "Chart data",
        "diagram": "Diagram as a list of steps",
        "maths": "Formula",
        "review_state": "Review state",
    },
    "fr": {
        "site": "poker-claims-lab",
        "claims": "Toutes les fiches",
        "glossary": "Glossaire",
        "protocol": "Protocole (en anglais)",
        "policy": "Politique éditoriale (en anglais)",
        "benchmarks": "Bancs d'essai (en anglais)",
        "references": "Références (en anglais)",
        "ledger": "Registre des relectures (en anglais)",
        "preregistration": "Modèle de préenregistrement (en anglais)",
        "language": "English",
        "skip": "Aller au contenu",
        "outcome": "Résultat",
        "review": "Relecture indépendante",
        "scope": "Champ",
        "method": "Méthode",
        "assumptions": "Hypothèses",
        "evidence": "Fichiers de preuve",
        "references_word": "Références",
        "model": "Validité du modèle",
        "external": "Validité externe",
        "quantifier": "Quantificateur",
        "strongest": "Forme raisonnable la plus forte",
        "weaker": "Formes plus faibles qui survivent",
        "subclaims": "Sous-hypothèses",
        "evidence_type": "Type de preuve",
        "maturity": "Maturité",
        "challenge": "Contester ce verdict",
        "challenge_note": "Ouvrez une issue avec des preuves ; le registre des relectures consigne chaque contestation.",
        "source": "Fiche de référence",
        "footer": "Pages générées depuis les fiches par scripts/build_site.py. Le statut de relecture indépendante est affiché partout ; aucune fiche n'est encore relue.",
        "calculators": "Calculateurs pédagogiques",
        "calc_note": "Calculs jouets, à titre illustratif. Ils reproduisent le modèle en formule fermée de la fiche avec vos nombres ; ce ne sont pas des résultats empiriques validés et ils ne doivent pas servir d'aide à la décision en jeu.",
        "calc_error": "Les résultats du calculateur ne correspondent pas aux valeurs de référence Python ; la page n'est pas fiable tant que ce n'est pas corrigé.",
        "calc_ok": "Le calculateur correspond aux valeurs de référence Python.",
        "results": "Résultat",
        "formula": "Formule",
        "disclaimer": "Illustratif, pas une preuve",
        "all_claims": "Toutes les fiches",
        "previous": "Précédent",
        "next": "Suivant",
        "outcome_legend": "Ce que veulent dire les résultats",
        "no_translation": "Anglais seulement",
        "data_table": "Données du graphique",
        "diagram": "Schéma sous forme de liste d'étapes",
        "maths": "Formule",
        "review_state": "État de la relecture",
    },
}

CHIP_CLASS = {
    "supported": "good",
    "contradicted": "bad",
    "conditional": "warn",
    "inconclusive": "info",
    "not-assessed": "muted",
}

# --- LaTeX to readable text -------------------------------------------------

GREEK = {
    r"\alpha": "α", r"\beta": "β", r"\gamma": "γ", r"\delta": "δ", r"\varepsilon": "ε",
    r"\epsilon": "ε", r"\zeta": "ζ", r"\eta": "η", r"\theta": "θ", r"\lambda": "λ",
    r"\mu": "μ", r"\nu": "ν", r"\pi": "π", r"\rho": "ρ", r"\sigma": "σ", r"\tau": "τ",
    r"\phi": "φ", r"\chi": "χ", r"\psi": "ψ", r"\omega": "ω", r"\Delta": "Δ",
    r"\Sigma": "Σ", r"\Pi": "Π", r"\infty": "∞", r"\ell": "ℓ",
}
SYMBOLS = [
    (r"\\left|\\right", ""),
    (r"\\left", ""), (r"\\right", ""), (r"\\bigl", ""), (r"\\bigr", ""),
    (r"\\Bigl", ""), (r"\\Bigr", ""),
    (r"\\le", "≤"), (r"\\leq", "≤"), (r"\\ge", "≥"), (r"\\geq", "≥"),
    (r"\\neq", "≠"), (r"\\approx", "≈"), (r"\\equiv", "≡"),
    (r"\\lt", "<"), (r"\\gt", ">"),
    (r"\\pm", "±"), (r"\\times", "×"), (r"\\cdot", "×"), (r"\\div", "÷"),
    (r"\\Rightarrow", "⇒"), (r"\\Longrightarrow", "⇒"), (r"\\iff", "⇔"),
    (r"\\rightarrow", "→"), (r"\\to", "→"),
    (r"\\sum", "Σ"), (r"\\prod", "Π"), (r"\\int", "∫"),
    (r"\\blacksquare", "∎"), (r"\\square", "□"),
    (r"\\max", "max"), (r"\\min", "min"), (r"\\log", "log"), (r"\\ln", "ln"),
    (r"\\quad", "   "), (r"\\qquad", "     "),
    (r"\\,", " "), (r"\\;", " "), (r"\\!", ""), (r"\\ ", " "), (r"\\\\", "\n"),
    (r"\\%", "%"), (r"\\&", "&"), (r"\\#", "#"), (r"\\_", "_"), (r"\\{", "{"), (r"\\}", "}"),
]
#: Colour used by the sheets for "good / bad / conditional" numbers.
NUMBER_CLASS = {"1a7f37": "good", "cf222e": "bad", "bf8700": "warn", "8c959f": "muted", "0969da": "info"}


def _balanced(text: str, start: int) -> tuple[str, int]:
    """Content of the brace group starting at ``text[start] == '{'`` and the index after it."""
    depth, i = 0, start
    while i < len(text):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[start + 1 : i], i + 1
        i += 1
    return text[start + 1 :], len(text)


def latex_to_text(source: str) -> str:
    """Readable Unicode for the LaTeX subset the sheets use (no MathJax needed)."""
    text = source
    # \color{#rrggbb}{\textsf{X}} -> {X}, the colour is handled by the inline pass.
    text = re.sub(r"\\color\{#[0-9a-fA-F]{6}\}", "", text)
    # Keep the content of \text, \textsf, \mathrm, \operatorname-like wrappers.
    for command in (r"\textsf", r"\textrm", r"\textbf", r"\mathrm", r"\text", r"\mathit", r"\mathbf"):
        pattern = re.compile(re.escape(command) + r"\{")
        while True:
            match = pattern.search(text)
            if not match:
                break
            inner, end = _balanced(text, match.end() - 1)
            text = text[: match.start()] + inner + text[end:]
    # \underbrace{X}_{Y} -> X (label Y on the next line)
    while True:
        match = re.search(r"\\underbrace\{", text)
        if not match:
            break
        inner, end = _balanced(text, match.end() - 1)
        label = ""
        if text[end:].startswith("_"):
            lab, end2 = _balanced(text, end + 1)
            label = f"   ({lab})"
            end = end2
        text = text[: match.start()] + inner + label + text[end:]
    # \frac12 -> 1/2 (the shorthand has no braces).
    text = re.sub(r"\\[dt]?frac(\d)(\d)", r"\1/\2", text)
    # \frac{A}{B} -> (A)/(B), recursively.
    while True:
        match = re.search(r"\\[dt]?frac\{", text)
        if not match:
            break
        num, end = _balanced(text, match.end() - 1)
        if not text[end:].startswith("{"):
            text = text[: match.start()] + f"({num})" + text[end:]
            continue
        den, end2 = _balanced(text, end)
        text = text[: match.start()] + f"({num})/({den})" + text[end2:]
    # \sqrt{X} -> √(X)
    while True:
        match = re.search(r"\\sqrt\{", text)
        if not match:
            break
        inner, end = _balanced(text, match.end() - 1)
        text = text[: match.start()] + f"√({inner})" + text[end:]
    for command, replacement in GREEK.items():
        text = text.replace(command, replacement)
    for pattern, replacement in SYMBOLS:
        text = re.sub(pattern, replacement, text)
    text = re.sub(r"\^\{([^{}]*)\}", r"^\1", text)
    text = re.sub(r"_\{([^{}]*)\}", r"_\1", text)
    text = re.sub(r"\^([A-Za-z0-9])", r"^\1", text)
    text = re.sub(r"\\([A-Za-z]+)", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    text = re.sub(r"[ \t]{2,}", "  ", text)
    return "\n".join(line.rstrip() for line in text.splitlines()).strip()


def slug(text: str) -> str:
    """GitHub's heading anchor for ``text`` (emoji and punctuation removed)."""
    t = re.sub(r"<[^>]+>", "", text)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = t.replace("`", "").replace("*", "")
    t = html_mod.unescape(t)
    t = t.lower()
    t = re.sub(r"[^\w\s-]", "", t, flags=re.UNICODE)
    return re.sub(r"\s", "-", t)


# --- Markdown subset converter ---------------------------------------------

TAG_WHITELIST = re.compile(
    r"</?(?:details|summary|b|i|em|strong|br|span|sup|sub|div|a|p|ul|ol|li|table|tr|td|th|code|small)\b[^>]*>",
    re.I,
)


class Page:
    """One output page: its language, its source sheet and its links."""

    def __init__(self, out_path: str, lang: str, site: "Site"):
        self.out = out_path
        self.lang = lang
        self.site = site
        self.ids: set[str] = set()


class Site:
    def __init__(self, root: Path, out: Path):
        self.root = root
        self.out = out
        self.claims = load_claims(root / "claims")
        self.by_id = {c.id: c for c in self.claims}
        self.translations = {}
        for claim in self.claims:
            path = root / "claims" / "fr" / f"{claim.id}.md"
            if path.exists():
                self.translations[claim.id] = parse_translation(path.read_text(encoding="utf-8"), path)
        self.pages: dict[str, Page] = {}
        self.files: dict[str, str] = {}
        self.warnings: list[str] = []

    # -- URL mapping --------------------------------------------------------
    def page_for(self, repo_rel: str, lang: str) -> str | None:
        """Output page for a repo-relative source, for a page in ``lang``."""
        rel = repo_rel.removeprefix("./")
        if rel in ("", "."):
            return f"{lang}/index.html"
        if rel == "README.md":
            return f"{lang}/index.html"
        if rel == "claims/fr/README.md":
            return "fr/index.html"
        if rel == "claims" or rel == "claims/":
            return f"{lang}/index.html"
        claim = re.fullmatch(r"claims/([A-Z]+-\d{3})\.md", rel)
        if claim:
            cid = claim.group(1)
            return f"{'fr' if cid in self.translations and lang == 'fr' else 'en'}/{cid}.html"
        claim_fr = re.fullmatch(r"claims/fr/([A-Z]+-\d{3})\.md", rel)
        if claim_fr:
            return f"fr/{claim_fr.group(1)}.html"
        for code, (source, name) in GLOSSARY_PAGES.items():
            if rel == source:
                return f"{code}/{name}"
        if rel in DOC_PAGES:
            return f"en/{DOC_PAGES[rel]}"
        if rel in (PREREG_DIR, PREREG_DIR + "/"):
            return f"en/preregistrations/index.html"
        prereg = re.fullmatch(PREREG_DIR + r"/([A-Z]+-\d{3})\.md", rel)
        if prereg:
            return f"en/preregistrations/{prereg.group(1)}.html"
        if rel == "claims/README.md":
            return f"{lang}/index.html"
        return None

    def href(self, target: str, source_rel: str, page: Page) -> str | None:
        """Relative href from ``page`` to a link written in ``source_rel``."""
        if target.startswith("#"):
            return target
        path, _, anchor = target.partition("#")
        if not path:
            return "#" + anchor
        base = posixpath.normpath(posixpath.join(posixpath.dirname(source_rel), path))
        dest = self.page_for(base, page.lang)
        if dest is None:
            # Source code and templates are not pages: point at the file itself
            # rather than leaving a link a reader cannot follow. A path that is
            # not in the repository (an external tool such as data/pokereval)
            # stays plain text and is reported by the build.
            if (self.root / base).is_file():
                return f"{REPO_BLOB_URL}/{base}" + (f"#{anchor}" if anchor else "")
            return None
        href = posixpath.relpath(dest, posixpath.dirname(page.out))
        # The site index replaces README.md and has its own headings, so an
        # anchor written for GitHub's README ("#the-corpus") would dangle.
        if base in ("README.md", "claims/fr/README.md"):
            anchor = ""
        return f"{href}#{anchor}" if anchor else href

    # -- inline markup ------------------------------------------------------
    def inline(self, text: str, page: Page, source_rel: str) -> str:
        """Inline Markdown of one line: links, maths, code, emphasis, raw tags."""
        stash: list[str] = []

        def keep(fragment: str) -> str:
            stash.append(fragment)
            return f"\x00{len(stash) - 1}\x00"

        # 1. Links and images first: the label is converted recursively, so no
        #    placeholder from this call can leak into the nested one.
        text = re.sub(
            r"!\[([^\]]*)\]\(([^)\s]+)\)",
            lambda m: keep(f'<span class="muted">[image: {html_mod.escape(m.group(1))}]</span>'),
            text,
        )

        def link(match: re.Match[str]) -> str:
            label, target = match.group(1), match.group(2)
            label_html = self.inline(label, page, source_rel)
            alt = self.href(target, source_rel, page)
            if alt is None:
                if "://" in target:
                    return keep(f'<a href="{html_mod.escape(target)}" rel="noopener">{label_html}</a>')
                self.warnings.append(f"{page.out}: link to {target!r} has no page on this site; shown as text")
                return keep(f'<span class="muted" title="not published on this site">{label_html}</span>')
            return keep(f'<a href="{html_mod.escape(alt)}">{label_html}</a>')

        text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, text)

        # 2. Inline maths, with the sheets' colour convention, then inline code.
        def maths(match: re.Match[str]) -> str:
            raw = match.group(1).strip()
            coloured = re.fullmatch(r"\\color\{#([0-9a-fA-F]{6})\}\{\\textsf\{([^{}]*)\}\}", raw)
            if coloured:
                css = NUMBER_CLASS.get(coloured.group(1).lower(), "")
                return keep(f'<span class="{css}">{html_mod.escape(latex_to_text(coloured.group(2)))}</span>')
            return keep(f'<code class="math">{html_mod.escape(latex_to_text(raw))}</code>')

        text = re.sub(r"(?<!\$)\$(?!\$)([^$\n]+?)\$", maths, text)
        text = re.sub(r"`([^`\n]+)`", lambda m: keep(f"<code>{html_mod.escape(m.group(1))}</code>"), text)

        # 3. Escape HTML, but keep the small set of tags the sheets use.
        text = TAG_WHITELIST.sub(lambda m: keep(m.group(0)), text)
        text = html_mod.escape(text, quote=False)
        text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
        text = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", text)
        return re.sub(r"\x00(\d+)\x00", lambda m: stash[int(m.group(1))], text)

    # -- block markup -------------------------------------------------------
    def blocks(self, lines: list[str], page: Page, source_rel: str) -> list[str]:
        out: list[str] = []
        i = 0
        paragraph: list[str] = []

        def flush() -> None:
            if paragraph:
                out.append(f"<p>{self.inline(' '.join(paragraph), page, source_rel)}</p>")
                paragraph.clear()

        while i < len(lines):
            line = lines[i]
            stripped = line.strip()

            if stripped.startswith("```"):
                flush()
                fence, body = self.fence(lines, i, page, source_rel)
                out.extend(fence)
                i = body
                continue

            if not stripped:
                flush()
                i += 1
                continue

            if stripped.startswith("<!--"):
                while i < len(lines) and "-->" not in lines[i]:
                    i += 1
                i += 1
                continue

            heading = re.match(r"^(#{1,6})\s+(.*)$", stripped)
            if heading:
                flush()
                level = len(heading.group(1))
                text = heading.group(2)
                anchor = slug(text)
                while anchor in page.ids:
                    anchor += "-1"
                page.ids.add(anchor)
                out.append(
                    f'<h{level} id="{anchor}">{self.inline(text, page, source_rel)}</h{level}>'
                )
                i += 1
                continue

            anchor_tag = re.match(r'<a\s+id="([^"]+)"\s*>\s*</a>\s*$', stripped)
            if anchor_tag:
                page.ids.add(anchor_tag.group(1))
                out.append(f'<span id="{anchor_tag.group(1)}"></span>')
                i += 1
                continue

            if stripped.lower().startswith("<details"):
                flush()
                out.append("<details>")
                i += 1
                continue
            if stripped.lower() == "</details>":
                flush()
                out.append("</details>")
                i += 1
                continue
            summary = re.match(r"<summary>(.*)</summary>", stripped, re.I)
            if summary:
                flush()
                out.append(f"<summary>{self.inline(summary.group(1), page, source_rel)}</summary>")
                i += 1
                continue

            if stripped.startswith(">"):
                flush()
                quote: list[str] = []
                while i < len(lines) and lines[i].strip().startswith(">"):
                    quote.append(re.sub(r"^\s*>\s?", "", lines[i]))
                    i += 1
                out.extend(self.quote(quote, page, source_rel))
                continue

            if stripped.startswith("|") and i + 1 < len(lines) and re.match(r"^\|?[\s:|-]+\|", lines[i + 1].strip()):
                flush()
                table, i = self.table(lines, i, page, source_rel)
                out.append(table)
                continue

            if re.match(r"^\s*[-*]\s+(\[[ x]\]\s+)?", line) or re.match(r"^\s*\d+\.\s+", line):
                flush()
                listing, i = self.listing(lines, i, page, source_rel)
                out.append(listing)
                continue

            if stripped in ("---", "***", "___"):
                flush()
                out.append("<hr>")
                i += 1
                continue

            paragraph.append(stripped)
            i += 1

        flush()
        return out

    def fence(self, lines: list[str], i: int, page: Page, source_rel: str) -> tuple[list[str], int]:
        opener = lines[i].strip()
        language = opener[3:].strip().split()[0] if opener[3:].strip() else ""
        i += 1
        body: list[str] = []
        while i < len(lines) and not lines[i].strip().startswith("```"):
            body.append(lines[i])
            i += 1
        i += 1  # closing fence
        source = "\n".join(body)
        if language == "math":
            readable = html_mod.escape(latex_to_text(source))
            return (
                [
                    f'<pre class="math" aria-label="{SITE_TEXT[page.lang]["maths"]}">{readable}</pre>',
                    "<details>",
                    f'<summary>{SITE_TEXT[page.lang]["maths"]} (LaTeX source)</summary>',
                    f"<pre><code>{html_mod.escape(source)}</code></pre>",
                    "</details>",
                ],
                i,
            )
        if language == "mermaid":
            return (self.mermaid(source, page), i)
        css = " class=\"lang-bash\"" if language in ("bash", "sh", "console") else ""
        return ([f"<pre{css}><code>{html_mod.escape(source)}</code></pre>"], i)

    def mermaid(self, source: str, page: Page) -> list[str]:
        t = SITE_TEXT[page.lang]
        lines = [line for line in source.splitlines() if line.strip() and not line.strip().startswith("%%")]
        if any("xychart-beta" in line for line in lines):
            title = next((re.search(r'title\s+"([^"]+)"', line).group(1) for line in lines if "title " in line), "")
            axis = next((line for line in lines if "x-axis" in line), "")
            labels = re.findall(r'"([^"]*)"', axis)[1:] if axis else []
            series = [(re.match(r"\s*(line|bar)\s", line).group(1), [v.strip() for v in re.search(r"\[([^\]]*)\]", line).group(1).split(",")])
                      for line in lines if re.match(r"\s*(line|bar)\s", line)]
            if labels and series:
                rows = []
                for idx, (kind, values) in enumerate(series, 1):
                    cells = "".join(f"<td>{html_mod.escape(v)}</td>" for v in values)
                    rows.append(f'<tr><th scope="row">{"Line" if kind == "line" else "Bar"} {idx}</th>{cells}</tr>')
                head = "".join(f'<th scope="col">{html_mod.escape(label)}</th>' for label in labels)
                return [
                    "<table>",
                    f"<caption>{html_mod.escape(title)} — {t['data_table']}</caption>",
                    f"<thead><tr><th scope=\"col\">{t['data_table']}</th>{head}</tr></thead>",
                    "<tbody>",
                    *rows,
                    "</tbody>",
                    "</table>",
                ]
        edges = []
        nodes: dict[str, str] = {}

        def label_of(raw: str) -> str:
            return re.sub(r"<br\s*/?>", " ", raw).replace('"', "").strip()

        for line in lines:
            for node_id, label in re.findall(r'([A-Za-z][\w]*)\s*[\[\(\{]+"?([^"\]\)\}]+)"?[\]\)\}]', line):
                nodes.setdefault(node_id, label_of(label))
            # Drop inline node declarations so "H{\"You\"} -->|x| V" still parses.
            bare = re.sub(r'\[[^\]]*\]|\{[^}]*\}|\([^)]*\)', "", line).replace(":", " ")
            edge = re.match(
                r"\s*([A-Za-z][\w]*)\s*(?:-\.+->|-->|---|==>)\s*(?:\|([^|]*)\|\s*)?([A-Za-z][\w]*)",
                bare,
            )
            if edge:
                edges.append((edge.group(1), edge.group(3), label_of(edge.group(2) or "")))
        if edges:
            items = [
                f'<li>{html_mod.escape(nodes.get(a, a))} → {html_mod.escape(nodes.get(b, b))}'
                + (f" <span class=\"muted\">({html_mod.escape(label)})</span>" if label else "")
                + "</li>"
                for a, b, label in edges
            ]
            return [
                f'<p class="visually-hidden">{t["diagram"]}</p>',
                '<ol class="diagram">',
                *items,
                "</ol>",
                "<details>",
                f'<summary>{t["diagram"]} (mermaid source)</summary>',
                f"<pre><code>{html_mod.escape(source)}</code></pre>",
                "</details>",
            ]
        return [
            "<details>",
            f'<summary>{t["diagram"]} (mermaid source)</summary>',
            f"<pre><code>{html_mod.escape(source)}</code></pre>",
            "</details>",
        ]

    def quote(self, lines: list[str], page: Page, source_rel: str) -> list[str]:
        first = lines[0].strip() if lines else ""
        alert = re.match(r"\[!(TIP|NOTE|IMPORTANT|WARNING|CAUTION)\]\s*(.*)", first)
        if alert:
            kind = {"TIP": "tip", "NOTE": "note", "IMPORTANT": "note", "WARNING": "warning", "CAUTION": "caution"}[alert.group(1)]
            body_lines = ([alert.group(2)] if alert.group(2) else []) + lines[1:]
            body = self.blocks(body_lines, page, source_rel)
            return [f'<aside class="alert {kind}" role="note">', *body, "</aside>"]
        body = self.blocks([line if line else "" for line in lines], page, source_rel)
        return ["<blockquote>", *body, "</blockquote>"]

    def table(self, lines: list[str], i: int, page: Page, source_rel: str) -> tuple[str, int]:
        def cells(row: str) -> list[str]:
            row = row.strip()
            row = row[1:] if row.startswith("|") else row
            row = row[:-1] if row.endswith("|") else row
            return [cell.strip() for cell in re.split(r"(?<!\\)\|", row)]

        header = cells(lines[i])
        aligns = []
        for spec in cells(lines[i + 1]):
            spec = spec.strip()
            aligns.append("center" if spec.startswith(":") and spec.endswith(":") else "right" if spec.endswith(":") else "left")
        i += 2
        rows = []
        while i < len(lines) and lines[i].strip().startswith("|"):
            rows.append(cells(lines[i]))
            i += 1
        head = "".join(
            f'<th scope="col" style="text-align:{aligns[k] if k < len(aligns) else "left"}">'
            f"{self.inline(cell, page, source_rel)}</th>"
            for k, cell in enumerate(header)
        )
        body = []
        for row in rows:
            tds = "".join(
                f'<td style="text-align:{aligns[k] if k < len(aligns) else "left"}">{self.inline(cell, page, source_rel)}</td>'
                for k, cell in enumerate(row)
            )
            body.append(f"<tr>{tds}</tr>")
        return (f"<table><thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table>", i)

    def listing(self, lines: list[str], i: int, page: Page, source_rel: str) -> tuple[str, int]:
        ordered = bool(re.match(r"^\s*\d+\.\s+", lines[i]))
        items: list[str] = []
        while i < len(lines):
            line = lines[i]
            if not line.strip():
                # A blank line ends the list only if the next line is not an item.
                if i + 1 >= len(lines) or not (
                    re.match(r"^\s*[-*]\s+", lines[i + 1]) or re.match(r"^\s*\d+\.\s+", lines[i + 1])
                ):
                    break
                i += 1
                continue
            item = re.match(r"^\s*(?:[-*]|\d+\.)\s+(?:\[[ x]\]\s+)?(.*)$", line)
            if item:
                items.append(item.group(1))
                i += 1
                continue
            if line.startswith("  ") and items:
                items[-1] += " " + line.strip()
                i += 1
                continue
            break
        tag = "ol" if ordered else "ul"
        rendered = []
        for item in items:
            task = re.match(r"^\[[ x]\]\s+(.*)$", item)
            prefix = "☐ " if task else ""
            rendered.append(f"<li>{prefix}{self.inline(task.group(1) if task else item, page, source_rel)}</li>")
        return (f"<{tag}>" + "".join(rendered) + f"</{tag}>", i)


# --- Page shell -------------------------------------------------------------

def nav(page: Page, claim: Claim | None = None) -> str:
    t = SITE_TEXT[page.lang]
    depth = "../" * page.out.count("/")
    links = [f'<a class="brand" href="{depth}{page.lang}/index.html">{t["site"]}</a>']
    links.append(f'<a href="{depth}{page.lang}/index.html">{t["claims"]}</a>')
    links.append(f'<a href="{depth}{page.lang}/{"glossary.html" if page.lang == "en" else "glossaire.html"}">{t["glossary"]}</a>')
    links.append(f'<a href="{depth}en/protocol.html">{t["protocol"]}</a>')
    links.append(f'<a href="{depth}en/review-ledger.html">{t["ledger"]}</a>')
    other = "fr" if page.lang == "en" else "en"
    if claim is not None:
        links.append(f'<a href="{depth}{other}/{claim.id}.html" hreflang="{other}" lang="{other}">{t["language"]}</a>')
    elif page.out.endswith("index.html"):
        links.append(f'<a href="{depth}{other}/index.html" hreflang="{other}" lang="{other}">{t["language"]}</a>')
    else:
        links.append(f'<a href="{depth}{other}/index.html" hreflang="{other}" lang="{other}">{t["language"]}</a>')
    return (
        f'<header class="site"><div class="inner"><nav aria-label="{t["claims"]}">'
        + "".join(links)
        + "</div></header>"
    )


def document(title: str, body: str, page: Page, claim: Claim | None = None) -> str:
    t = SITE_TEXT[page.lang]
    return (
        "<!DOCTYPE html>\n"
        f'<html lang="{page.lang}">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{html_mod.escape(title)}</title>\n"
        '<meta name="referrer" content="no-referrer">\n'
        f"<style>{CSS}</style>\n</head>\n<body>\n"
        f'<a class="skip" href="#main">{t["skip"]}</a>\n'
        + nav(page, claim)
        + f'\n<main id="main">\n{body}\n</main>\n'
        + f'<footer class="site"><div class="inner"><p>{t["footer"]}</p></div></footer>\n'
        "</body>\n</html>\n"
    )


def chips(claim: Claim, lang: str) -> str:
    t = TEXT[lang]
    st = SITE_TEXT[lang]
    kinds = " · ".join(t["kind"][k] for k in claim.evidence_types) or "—"
    items = [
        f'<li class="chip {CHIP_CLASS[claim.outcome]}">{t["outcome"][claim.outcome]}</li>',
        f'<li class="chip">{st["review"]}: {t["review"][claim.review]}</li>',
        f'<li class="chip">{st["evidence_type"]}: {html_mod.escape(kinds)}</li>',
        f'<li class="chip">{st["maturity"]}: {t["maturity"][claim.maturity]}</li>',
    ]
    return '<ul class="chips">' + "".join(items) + "</ul>"


# --- Calculators ------------------------------------------------------------

CALCULATOR_JS = r"""/*
 * Formulas of the three teaching calculators, kept in one file so they can be
 * checked against the Python reference values (assets/fixtures.json) by the
 * test suite and by the page itself. Plain ES5-compatible JavaScript, no
 * dependency, no network access.
 *
 * These are the sheet models, not empirical results:
 *  - EV-003:  bet gain = (2e - 1) * B,  call gain = (1 - e)(P + 2B) - B
 *  - STAT-005: impact = f * l (bb/100), priority = f * l * r / h
 *  - STAT-002: half-width = z * sd / sqrt(hands / 100), z = 1.959963984540054 at 95 %
 *    (displayed as 1.96 in the sheets)
 */
(function (global) {
  "use strict";

  /* 97.5 % normal quantile; the sheets display it rounded to 1.96. */
  var Z95 = 1.959963984540054;

  var Calc = {
    Z95: Z95,

    ev003: function (pot, bet, equity) {
      if (!(pot > 0) || !(bet > 0)) { throw new Error("pot and bet must be positive"); }
      if (!(equity >= 0 && equity <= 1)) { throw new Error("equity must be in [0, 1]"); }
      return {
        bet_gain: (2 * equity - 1) * bet,
        call_gain: (1 - equity) * (pot + 2 * bet) - bet,
        lower: 0.5,
        upper: (pot + bet) / (pot + 2 * bet)
      };
    },

    stat005: function (frequency, loss, recoverable, hours) {
      if (!(frequency >= 0) || !(loss >= 0)) { throw new Error("frequency and loss must be non-negative"); }
      if (!(recoverable >= 0 && recoverable <= 1)) { throw new Error("recoverable share must be in [0, 1]"); }
      if (!(hours > 0)) { throw new Error("study hours must be positive"); }
      var impact = frequency * loss;
      return { impact: impact, recoverable: impact * recoverable, priority: (impact * recoverable) / hours };
    },

    stat002: function (winrate, sd, hands) {
      if (!(sd > 0)) { throw new Error("standard deviation must be positive"); }
      if (!(hands > 0)) { throw new Error("hands must be positive"); }
      var half = Z95 * sd / Math.sqrt(hands / 100);
      return { half_width: half, low: winrate - half, high: winrate + half };
    },

    handsForMargin: function (sd, margin) {
      if (!(sd > 0) || !(margin > 0)) { throw new Error("sd and margin must be positive"); }
      return Math.ceil(100 * Math.pow(Z95 * sd / margin, 2));
    },

    /* Compare the functions above with the Python-generated fixtures. */
    checkFixtures: function (fixtures) {
      var failures = [];
      function close(a, b) {
        var scale = Math.max(1, Math.abs(a), Math.abs(b));
        return Math.abs(a - b) <= 1e-9 * scale;
      }
      function compare(label, got, want) {
        Object.keys(want).forEach(function (key) {
          if (typeof want[key] === "number" && !close(got[key], want[key])) {
            failures.push(label + "." + key + ": js " + got[key] + " vs python " + want[key]);
          }
        });
      }
      if (fixtures && fixtures.ev003) {
        fixtures.ev003.cases.forEach(function (c, i) {
          compare("ev003[" + i + "]", Calc.ev003(c.pot, c.bet, c.equity), c.expected);
        });
      }
      if (fixtures && fixtures.stat005) {
        fixtures.stat005.cases.forEach(function (c, i) {
          compare("stat005[" + i + "]", Calc.stat005(c.frequency, c.loss, c.recoverable, c.hours), c.expected);
        });
      }
      if (fixtures && fixtures.stat002) {
        fixtures.stat002.cases.forEach(function (c, i) {
          compare("stat002[" + i + "]", Calc.stat002(c.winrate, c.sd, c.hands), c.expected);
        });
        fixtures.stat002.hands_for_margin.forEach(function (c, i) {
          var got = Calc.handsForMargin(c.sd, c.margin);
          if (got !== c.hands) { failures.push("hands_for_margin[" + i + "]: js " + got + " vs python " + c.hands); }
        });
      }
      return failures;
    },

    init: function (fixtures) {
      function value(id) {
        var el = document.getElementById(id);
        var parsed = el ? parseFloat(el.value) : NaN;
        return parsed;
      }
      function setText(id, text) {
        var el = document.getElementById(id);
        if (el) { el.textContent = text; }
      }
      function runEv003() {
        try {
          var r = Calc.ev003(value("ev003-pot"), value("ev003-bet"), value("ev003-equity"));
          setText("ev003-bet-gain", r.bet_gain.toFixed(2) + " chips");
          setText("ev003-call-gain", r.call_gain.toFixed(2) + " chips");
          setText("ev003-window", "equity between " + r.lower.toFixed(3) + " and " + r.upper.toFixed(3) +
                  " (" + (r.bet_gain > 0 && r.call_gain > 0 ? "both decisions profitable" : "outside the window") + ")");
        } catch (err) { setText("ev003-window", "Check the inputs: " + err.message); }
      }
      function runStat005() {
        try {
          var r = Calc.stat005(value("stat005-frequency"), value("stat005-loss"),
                               value("stat005-recoverable"), value("stat005-hours"));
          setText("stat005-impact", r.impact.toFixed(3) + " bb/100");
          setText("stat005-recoverable", r.recoverable.toFixed(3) + " bb/100");
          setText("stat005-priority", r.priority.toFixed(3) + " bb/100 per study hour");
        } catch (err) { setText("stat005-priority", "Check the inputs: " + err.message); }
      }
      function runStat002() {
        try {
          var r = Calc.stat002(value("stat002-winrate"), value("stat002-sd"), value("stat002-hands"));
          setText("stat002-interval", "[" + r.low.toFixed(2) + ", " + r.high.toFixed(2) + "] bb/100 (± " +
                  r.half_width.toFixed(2) + ")");
          var needed = Calc.handsForMargin(value("stat002-sd"), 1);
          setText("stat002-needed", needed.toLocaleString("en-US") + " hands for ± 1 bb/100");
        } catch (err) { setText("stat002-interval", "Check the inputs: " + err.message); }
      }
      var wiring = [
        ["ev003-pot", runEv003], ["ev003-bet", runEv003], ["ev003-equity", runEv003],
        ["stat005-frequency", runStat005], ["stat005-loss", runStat005],
        ["stat005-recoverable", runStat005], ["stat005-hours", runStat005],
        ["stat002-winrate", runStat002], ["stat002-sd", runStat002], ["stat002-hands", runStat002]
      ];
      wiring.forEach(function (pair) {
        var el = document.getElementById(pair[0]);
        if (el) { el.addEventListener("input", pair[1]); }
      });
      var banner = document.getElementById("fixtures-status");
      if (banner) {
        var failures = Calc.checkFixtures(fixtures);
        banner.textContent = failures.length ? banner.getAttribute("data-error") : banner.getAttribute("data-ok");
        banner.className = failures.length ? "error" : "muted";
        if (failures.length) { banner.setAttribute("data-failures", failures.join("; ")); }
        document.documentElement.setAttribute("data-fixtures-ok", failures.length ? "false" : "true");
      }
      runEv003(); runStat005(); runStat002();
    }
  };

  if (typeof module !== "undefined" && module.exports) { module.exports = Calc; }
  global.Calc = Calc;
})(typeof globalThis !== "undefined" ? globalThis : this);
"""


def fixtures() -> dict:
    """Reference values computed by the Python modules the sheets rely on."""
    ev003_cases = []
    for pot, bet, equity in [(100.0, 100 / 3, 0.7), (100.0, 100.0, 0.7), (10.0, 10.0, 0.5),
                             (10.0, 10.0, 0.5001), (10.0, 10.0, 0.9999), (1.0, 1000.0, 0.9)]:
        lower, upper = ev.mutual_profit_interval(pot, bet)
        ev003_cases.append({
            "pot": pot, "bet": bet, "equity": equity,
            "expected": {
                "bet_gain": float(ev.value_bet_gain(equity, pot, bet)),
                "call_gain": float(ev.villain_call_gain(equity, pot, bet)),
                "lower": float(lower), "upper": float(upper),
            },
        })
    stat005_cases = []
    for frequency, loss, recoverable, hours in [(20.0, 0.1, 0.8, 2.0), (0.5, 8.0, 0.5, 10.0),
                                                (0.5, 8.0, 0.9, 2.0), (0.0, 5.0, 1.0, 1.0),
                                                (12.3, 0.37, 0.65, 3.5)]:
        spot = spots.Spot("toy", frequency, loss, recoverable, hours)
        stat005_cases.append({
            "frequency": frequency, "loss": loss, "recoverable": recoverable, "hours": hours,
            "expected": {
                "impact": float(spot.impact_bb100),
                "recoverable": float(spot.recoverable_bb100),
                "priority": float(spot.priority),
            },
        })
    stat002_cases = []
    for winrate, sd, hands in [(5.0, 100.0, 50_000), (0.0, 100.0, 10_000),
                               (-2.5, 80.0, 250_000), (3.0, 150.0, 1_000_000)]:
        low, high = stats.winrate_interval(winrate, sd, hands)
        half = stats.standard_error(sd, hands) * stats.z_for_confidence(0.95)
        stat002_cases.append({
            "winrate": winrate, "sd": sd, "hands": hands,
            "expected": {"half_width": half, "low": low, "high": high},
        })
    hands_for = []
    for sd, margin in [(100.0, 1.0), (100.0, 2.0), (100.0, 5.0), (100.0, 10.0), (150.0, 1.0)]:
        hands_for.append({"sd": sd, "margin": margin, "hands": stats.hands_for_margin(sd, margin)})
    top = spots.top_share([0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1, 0.05], 0.2)
    return {
        "generated_by": "scripts/build_site.py from poker_claims_lab.ev / spots / stats",
        "ev003": {"cases": ev003_cases},
        "stat005": {"cases": stat005_cases, "top_share_example": top},
        "stat002": {"cases": stat002_cases, "hands_for_margin": hands_for},
    }


def calculator(page: Page, kind: str) -> str:
    t = SITE_TEXT[page.lang]
    if kind == "ev003":
        fields = [
            ("ev003-pot", "Pot P (chips)", 100.0, "0.01", "pot already in the middle, in chips"),
            ("ev003-bet", "Bet B (chips)", 33.0, "0.01", "the bet you are considering, in chips"),
            ("ev003-equity", "Your equity e (0–1)", 0.7, "0.01", "share of the pot your hand wins at showdown"),
        ]
        results = [
            ("ev003-bet-gain", "Your bet minus checking: (2e − 1) × B"),
            ("ev003-call-gain", "Opponent's call minus folding: (1 − e)(P + 2B) − B"),
            ("ev003-window", "Both are positive only between e = 1/2 and e = (P + B)/(P + 2B)"),
        ]
        source = "EV-003"
    elif kind == "stat005":
        fields = [
            ("stat005-frequency", "Frequency f (per 100 hands)", 20.0, "0.01", "how often the spot occurs"),
            ("stat005-loss", "Loss per occurrence ℓ (bb)", 0.1, "0.01", "EV given up each time, in big blinds"),
            ("stat005-recoverable", "Recoverable share r (0–1)", 0.8, "0.01", "part of the loss study could fix (an assumption)"),
            ("stat005-hours", "Study hours h", 2.0, "0.1", "time needed to fix it (an assumption)"),
        ]
        results = [
            ("stat005-impact", "Impact: f × ℓ (bb/100)"),
            ("stat005-recoverable", "Recoverable: f × ℓ × r (bb/100)"),
            ("stat005-priority", "Priority: f × ℓ × r / h (bb/100 per study hour)"),
        ]
        source = "STAT-005"
    else:
        fields = [
            ("stat002-winrate", "Observed winrate (bb/100)", 5.0, "0.1", "your result so far"),
            ("stat002-sd", "Standard deviation σ (bb/100)", 100.0, "1", "typical swing; 100 is a usual order of magnitude"),
            ("stat002-hands", "Hands played n", 50_000, "1000", "number of hands in the sample"),
        ]
        results = [
            ("stat002-interval", "95 % interval: x̄ ± 1.96 × σ / √(n/100)"),
            ("stat002-needed", "Hands needed for a given precision: 100 × (1.96σ/m)²"),
        ]
        source = "STAT-002"
    inputs = "".join(
        f'<div><label for="{fid}">{html_mod.escape(label)}</label>'
        f'<input id="{fid}" name="{fid}" type="number" step="{step}" value="{value}" inputmode="decimal" '
        f'aria-describedby="{fid}-help"><p class="illustrative" id="{fid}-help">{html_mod.escape(help_text)}</p></div>'
        for fid, label, value, step, help_text in fields
    )
    outputs = "".join(
        f'<div><span class="illustrative">{html_mod.escape(label)}</span>'
        f'<output id="{oid}" for="{" ".join(f[0] for f in fields)}" aria-live="polite">—</output></div>'
        for oid, label in results
    )
    return (
        f'<section class="calc" aria-labelledby="calc-{kind}">'
        f'<h2 id="calc-{kind}">{t["calculators"]} — {source}</h2>'
        f'<p class="illustrative">{t["calc_note"]}</p>'
        f'<fieldset><legend class="visually-hidden">{t["calculators"]}</legend>{inputs}</fieldset>'
        f'<div class="result">{outputs}</div>'
        f'<p id="fixtures-status" class="muted" role="status" data-ok="{html_mod.escape(t["calc_ok"])}" '
        f'data-error="{html_mod.escape(t["calc_error"])}">—</p>'
        "</section>"
    )


# --- Pages ------------------------------------------------------------------

def claim_page(site: Site, claim: Claim, lang: str) -> str:
    t = TEXT[lang]
    st = SITE_TEXT[lang]
    out = f"{'fr' if lang == 'fr' and claim.id in site.translations else 'en'}/{claim.id}.html"
    page = Page(out, lang, site)
    tr = site.translations.get(claim.id) if lang == "fr" else None
    if tr is not None:
        source_rel, title, statement = f"claims/fr/{claim.id}.md", tr.title, tr.claim
        scope, method, assumptions = tr.scope, tr.method, tr.assumptions
        strongest, weaker = tr.strongest_form, tr.weaker_forms
        body_source = (site.root / "claims" / "fr" / f"{claim.id}.md").read_text(encoding="utf-8")
        sub_statement = {sub.id: tr.subclaim(sub) for sub in claim.subclaims}
    else:
        source_rel, title, statement = f"claims/{claim.id}.md", claim.title, claim.claim
        scope, method, assumptions = claim.scope, claim.method, claim.assumptions
        strongest, weaker = claim.strongest_form, claim.weaker_forms
        body_source = (site.root / "claims" / f"{claim.id}.md").read_text(encoding="utf-8")
        sub_statement = {sub.id: sub.statement for sub in claim.subclaims}

    meta_rows = [
        (st["outcome"], f'{t["outcome"][claim.outcome]} — {t["outcome_meaning"][claim.outcome]}'),
        (st["review"], f'{t["review"][claim.review]} — {t["review_meaning"][claim.review]}'),
        (st["scope"], scope),
        (st["quantifier"], f'{t["quantifier"][claim.quantifier]} — {t["quantifier_meaning"][claim.quantifier]}'),
        (st["strongest"], strongest),
        (st["weaker"], "<br>".join(f"— {html_mod.escape(w)}" for w in weaker) or "—"),
        (st["method"], method),
        (st["model"], t["model_meaning"][claim.model_validity]),
        (st["external"], t["external_meaning"][claim.external_validity]),
        (st["evidence"], ", ".join(f"<code>{html_mod.escape(e)}</code>" for e in claim.evidence) or "—"),
    ]
    meta = '<dl class="meta">' + "".join(f"<dt>{html_mod.escape(k)}</dt><dd>{v}</dd>" for k, v in meta_rows) + "</dl>"
    subs = ""
    if claim.subclaims:
        rows = "".join(
            f'<tr><th scope="row">{sub.id}</th><td>{html_mod.escape(sub_statement[sub.id])}</td>'
            f'<td><span class="chip {CHIP_CLASS[sub.outcome]}">{t["outcome"][sub.outcome]}</span></td>'
            f'<td>{", ".join(t["kind"][k] for k in sub.evidence_types) or "—"}</td></tr>'
            for sub in claim.subclaims
        )
        subs = (
            f"<h2>{st['subclaims']}</h2><table><caption>{st['subclaims']}</caption>"
            f'<thead><tr><th scope="col">{st["subclaims"]}</th><th scope="col">{t["claim"]}</th>'
            f'<th scope="col">{st["outcome"]}</th><th scope="col">{st["evidence_type"]}</th></tr></thead>'
            f"<tbody>{rows}</tbody></table>"
        )
    body_md = _split(body_source, site.root / source_rel)[1]
    body = "\n".join(site.blocks(body_md.splitlines(), page, source_rel))
    order = [c.id for c in site.claims]
    idx = order.index(claim.id)
    prev_id = order[idx - 1] if idx > 0 else None
    next_id = order[idx + 1] if idx + 1 < len(order) else None
    pager = '<nav class="pager" aria-label="' + html_mod.escape(st["all_claims"]) + '">'
    pager += (
        f'<a rel="prev" href="{prev_id}.html">← {prev_id}</a>' if prev_id else "<span></span>"
    )
    pager += f'<a href="index.html">{st["all_claims"]}</a>'
    pager += (
        f'<a rel="next" href="{next_id}.html">{next_id} →</a>' if next_id else "<span></span>"
    )
    pager += "</nav>"
    challenge = (
        f'<p><a href="{CHALLENGE_URL}" rel="noopener">{st["challenge"]}</a> — {st["challenge_note"]}</p>'
        f'<p><a href="../en/review-ledger.html">{st["ledger"]}</a> · '
        f'<a href="../en/{DOC_PAGES["docs/PROTOCOL.md"]}">{st["protocol"]}</a></p>'
    )
    calc = ""
    if claim.id in ("EV-003", "STAT-005", "STAT-002"):
        kind = {"EV-003": "ev003", "STAT-005": "stat005", "STAT-002": "stat002"}[claim.id]
        calc = calculator(page, kind)
    head = (
        f"<h1><span class=\"id\">{claim.id}</span> · {html_mod.escape(title)}</h1>"
        + chips(claim, lang)
        + f'<p class="claim">{html_mod.escape(statement)}</p>'
        + meta
        + subs
        + calc
        + body
        + f"<h2>{st['review']}</h2>{challenge}"
        + pager
    )
    site.pages[out] = page
    return document(f"{claim.id} · {title}", head, page, claim)


def index_page(site: Site, lang: str) -> str:
    st = SITE_TEXT[lang]
    t = TEXT[lang]
    page = Page(f"{lang}/index.html", lang, site)
    tr = site.translations if lang == "fr" else {}
    rows = []
    for claim in site.claims:
        has_fr = claim.id in site.translations
        if lang == "fr" and not has_fr:
            continue
        title = site.translations[claim.id].title if has_fr else claim.title
        if lang == "fr":
            other = f' · <a href="../en/{claim.id}.html" hreflang="en" lang="en">English</a>'
        elif has_fr:
            other = f' · <a href="../fr/{claim.id}.html" hreflang="fr" lang="fr">Français</a>'
        else:
            other = f' · <span class="muted">{st["no_translation"]}</span>'
        rows.append(
            f'<li><a class="title" href="{claim.id}.html">{html_mod.escape(title)}</a><br>'
            f'<span class="id">{claim.id}</span> · '
            f'<span class="chip {CHIP_CLASS[claim.outcome]}">{t["outcome"][claim.outcome]}</span> · '
            f'<span class="muted">{st["review"]}: {t["review"][claim.review]}</span>{other}</li>'
        )
    legend = "".join(
        f'<tr><th scope="row"><span class="chip {CHIP_CLASS[key]}">{t["outcome"][key]}</span></th>'
        f"<td>{html_mod.escape(t['outcome_meaning'][key])}</td></tr>"
        for key in ("supported", "contradicted", "conditional", "inconclusive", "not-assessed")
    )
    intro = (
        "<p>These pages are generated from the repository's claim sheets. Each sheet states a"
        " hypothesis, tests it with mathematics, simulations or data, and reports a separate"
        " outcome, evidence type, maturity and independent-review state.</p>"
        if lang == "en" else
        "<p>Ces pages sont générées depuis les fiches du dépôt. Chaque fiche énonce une hypothèse,"
        " la teste par les mathématiques, des simulations ou des données, et rapporte séparément"
        " le résultat, le type de preuve, la maturité et l'état de relecture indépendante.</p>"
    )
    body = (
        f"<h1>{st['claims']}</h1>{intro}"
        f'<ul class="claims">{"".join(rows)}</ul>'
        f"<h2>{st['outcome_legend']}</h2><table><tbody>{legend}</tbody></table>"
        f"<h2>{st['glossary']}</h2>"
        f'<p><a href="{"glossary.html" if lang == "en" else "glossaire.html"}">{st["glossary"]}</a> · '
        f'<a href="../en/protocol.html">{st["protocol"]}</a> · '
        f'<a href="../en/review-ledger.html">{st["ledger"]}</a> · '
        f'<a href="../en/editorial-policy.html">{st["policy"]}</a></p>'
    )
    site.pages[page.out] = page
    return document(f"{st['site']} · {st['claims']}", body, page)


def doc_page(site: Site, source_rel: str, lang: str, title: str, out_rel: str | None = None) -> str:
    page = Page(out_rel or f"{'fr' if source_rel == GLOSSARY_PAGES['fr'][0] else 'en'}/{DOC_PAGES.get(source_rel, GLOSSARY_PAGES[lang][1])}",
                lang, site)
    text = (site.root / source_rel).read_text(encoding="utf-8")
    body = "\n".join(site.blocks(text.splitlines(), page, source_rel))
    site.pages[page.out] = page
    return document(title, body, page)


def prereg_title(path: Path) -> str:
    """The heading a pre-registration gives itself."""
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return path.stem


def prereg_index_page(site: Site) -> str:
    """The studies the protocol points at, with their registration state."""
    page = Page("en/preregistrations/index.html", "en", site)
    rows = []
    for path in sorted((site.root / PREREG_DIR).glob("*.md")):
        text = path.read_text(encoding="utf-8")
        status = re.search(r"^\|\s*status\s*\|\s*(.+?)\s*\|", text, re.M)
        state = re.sub(r"[*_`]", "", status.group(1)) if status else "no status recorded"
        rows.append(
            f'<li><a class="title" href="{path.stem}.html">{html_mod.escape(prereg_title(path))}</a><br>'
            f'<span class="id">{path.stem}</span> · <span class="muted">{html_mod.escape(state)}</span></li>'
        )
    body = (
        "<h1>Pre-registrations</h1>"
        "<p>One pre-registration per empirical study: the population, the estimand, the decision"
        " bands, the hold-out split, the leakage guards, the multiplicity correction and the"
        " deviation log are fixed before any data is opened. They are drafts; none is registered"
        " until a commit hash, a UTC date and a named principal investigator are recorded in it.</p>"
        f'<ul class="claims">{"".join(rows)}</ul>'
        '<p><a href="../data-contract.html">Data contract</a> · '
        '<a href="../protocol.html">Protocol</a></p>'
    )
    site.pages[page.out] = page
    return document("Pre-registrations", body, page)


def build(out: Path) -> dict:
    site = Site(ROOT, out)
    files: dict[str, str] = {}
    files["index.html"] = document(
        "poker-claims-lab · des affirmations aux preuves",
        '<h1>poker-claims-lab</h1>'
        "<p>Claims about poker strategy, tested with mathematics, simulations and data.</p>"
        "<p>Des affirmations de stratégie au poker, testées par les mathématiques, des simulations et des données.</p>"
        '<ul class="claims">'
        f'<li><a class="title" href="en/index.html" hreflang="en" lang="en">English</a> — 16 claim sheets, protocol, glossary</li>'
        f'<li><a class="title" href="fr/index.html" hreflang="fr" lang="fr">Français</a> — 16 fiches, protocole, glossaire</li>'
        "</ul>"
        f'<p class="muted">Illustrative teaching pages. No sheet has been independently reviewed yet; '
        f'each page shows its review state. <a href="{CHALLENGE_URL}" rel="noopener">Challenge a verdict</a>.</p>',
        Page("index.html", "en", site),
    )
    for lang in ("en", "fr"):
        files[f"{lang}/index.html"] = index_page(site, lang)
        for claim in site.claims:
            if lang == "fr" and claim.id not in site.translations:
                continue
            out_rel = f"{'fr' if lang == 'fr' else 'en'}/{claim.id}.html"
            files[out_rel] = claim_page(site, claim, lang)
    files["en/glossary.html"] = doc_page(site, "docs/GLOSSARY.md", "en", "Glossary")
    files["fr/glossaire.html"] = doc_page(site, "docs/GLOSSAIRE.md", "fr", "Glossaire")
    for source_rel, name in DOC_PAGES.items():
        if not (ROOT / source_rel).exists():
            continue
        files[f"en/{name}"] = doc_page(site, source_rel, "en", Path(source_rel).stem.replace("_", " ").title())
    if (ROOT / PREREG_DIR).is_dir():
        files["en/preregistrations/index.html"] = prereg_index_page(site)
        for path in sorted((ROOT / PREREG_DIR).glob("*.md")):
            out_rel = f"en/preregistrations/{path.stem}.html"
            files[out_rel] = doc_page(
                site, f"{PREREG_DIR}/{path.name}", "en", prereg_title(path), out_rel=out_rel
            )
    data = fixtures()
    files["assets/fixtures.json"] = json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    files["assets/calc.js"] = CALCULATOR_JS
    # Calculator pages include the shared script.
    for out_rel in list(files):
        if out_rel.count("/") == 1 and out_rel.split("/")[1] in ("EV-003.html", "STAT-005.html", "STAT-002.html"):
            files[out_rel] = files[out_rel].replace(
                "</body>", '<script src="../assets/calc.js"></script>\n<script>'
                'if (window.Calc) { fetch("../assets/fixtures.json").then(function (r) { return r.json(); })'
                ".then(function (f) { Calc.init(f); })"
                '.catch(function () { Calc.init(null); }); }</script>\n</body>'
            )
    out.mkdir(parents=True, exist_ok=True)
    for rel, content in files.items():
        path = out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return {
        "files": sorted(files),
        "warnings": sorted(set(site.warnings)),
        "out": str(out),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", default=str(ROOT / "site"), help="output directory (default: site/)")
    args = parser.parse_args(argv)
    result = build(Path(args.out))
    print(f"{len(result['files'])} file(s) written to {result['out']}")
    for warning in result["warnings"]:
        print(f"warning: {warning}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
