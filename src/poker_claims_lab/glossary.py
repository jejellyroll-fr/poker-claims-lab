"""Glossary of the maths behind the claims, and links from the Markdown files to it.

``docs/GLOSSARY.md`` (English) and ``docs/GLOSSAIRE.md`` (French) explain each
notion once. Every entry carries an anchor ``<a id="..."></a>`` shared by the
two languages, so a sheet in either language links to ``GLOSSARY.md#variance``
or ``GLOSSAIRE.md#variance``.

``link_terms`` turns the **first** mention of each notion in a file into a
link to its glossary entry, and ``unlinked_terms`` lists notions a file
mentions without linking (``check`` fails on them). Only prose is touched:
fenced blocks (maths, diagrams, code), inline code and maths, existing links,
HTML tags, headings and the generated header are left alone.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

from .claims import repo_root

GLOSSARY = {"en": "docs/GLOSSARY.md", "fr": "docs/GLOSSAIRE.md"}


@dataclass(frozen=True)
class Term:
    id: str
    en: str  # regular expression matching the notion in English prose
    fr: str  # same, in French


# Order matters: a longer notion comes before a shorter one it contains
# ("conditional probability" before "probability", "denied equity" before
# "equity"), so that the longer one is linked as a whole.
TERMS = [
    # Probability and expected value
    Term("conditional-probability", r"conditional probabilit(?:y|ies)", r"probabilités? conditionnelles?"),
    Term("probability", r"probabilit(?:y|ies)", r"probabilités?"),
    Term("independence", r"independen(?:t|ce)(?! Chip)", r"indépendan(?:te?s?|ce)"),
    Term("expected-value", r"expected values?|expectation|\bEV\b(?!-\d)", r"espérances?(?: de gain)?|\bEV\b(?!-\d)"),
    Term("range", r"(?<=opponent's )ranges?|(?<=the )range(?= that calls| of hands)|\bcalling range|\branges\b|range(?=\*\*)",
         r"\branges?\b"),
    Term("denied-equity", r"denied equity|equity it \*?refuses|fold equity", r"équité refusée"),
    Term("realisation", r"realis(?:ation|ed equity|es?)|under-realises|over-realises", r"réalis(?:ation|ée)"),
    Term("equity", r"equit(?:y|ies)", r"équités?"),
    Term("pot-odds", r"pot odds", r"cotes? du pot"),
    Term("break-even", r"break-even", r"seuil de rentabilité|équité seuil"),
    # Variance and the long run
    Term("variance", r"variances?", r"variances?"),
    Term("standard-deviation", r"standard deviations?", r"écarts? types?"),
    Term("normal-distribution", r"normal (?:distribution|approximation)|approximately normal|standard normal",
         r"loi normale|approximation normale|à peu près normale?s?"),
    Term("central-limit-theorem", r"central limit theorem", r"théorème central limite"),
    Term("law-of-large-numbers", r"law of large numbers|long run", r"loi des grands nombres|long terme"),
    Term("square-root-law", r"square root", r"racine carrée"),
    Term("winrate", r"winrates?|bb/100", r"winrates?|bb/100"),
    # Measuring from data
    Term("sample", r"sample sizes?|samples?\b", r"échantillons?"),
    Term("standard-error", r"standard errors?", r"erreurs? types?"),
    Term("confidence-interval", r"confidence (?:intervals?|bounds?)|95 % interval",
         r"intervalles? de confiance|bornes? de confiance|intervalle à 95 %"),
    Term("power", r"\bpower\b", r"\bpuissance\b"),
    Term("non-inferiority", r"non-inferiority", r"non-infériorité"),
    Term("multiple-comparisons", r"Bonferroni", r"Bonferroni"),
    Term("hold-out", r"hold-out", r"échantillons? de test"),
    Term("pre-registration", r"pre-regist(?:er|ered|ration)", r"préenregistr(?:er|ée?s?|ement)"),
    Term("monte-carlo", r"Monte Carlo", r"Monte Carlo"),
    Term("bootstrap", r"bootstrap", r"bootstrap"),
    Term("correlation", r"correlat(?:ion|ed)s?", r"corrél(?:ation|ée)s?"),
    Term("persistence", r"persistence", r"persistance"),
    Term("pareto", r"Pareto|80/20", r"Pareto|80/20"),
    Term("concentration-curve", r"concentration curves?", r"courbes? de concentration"),
    # Game theory
    Term("kuhn-poker", r"Kuhn poker", r"poker de Kuhn"),
    Term("information-set", r"information sets?", r"ensembles? d'information"),
    Term("zero-sum", r"zero-sum", r"somme nulle"),
    Term("mixed-strategy", r"(?:mixed|pure) strateg(?:y|ies)", r"stratégies? (?:mixtes?|pures?)"),
    Term("best-response", r"best[- ]respon(?:se|ses|ding)", r"meilleures? réponses?"),
    Term("nash-equilibrium", r"(?:Nash )?equilibri(?:um|a)|\bGTO\b", r"(?<!s')(?<!s’)équilibres?(?: de Nash)?|\bGTO\b"),
    Term("game-value", r"game value|value of the game|minimax", r"valeur du jeu|minimax"),
    Term("indifference", r"indifferen(?:t|ce)", r"indifféren(?:te?s?|ce)"),
    Term("mdf", r"\bMDF\b|minimum defence frequency", r"\bMDF\b|fréquence minimale de défense"),
    Term("exploitability", r"exploitab(?:ility|le)", r"exploitab(?:ilité|les?)"),
    Term("nashconv", r"NashConv", r"NashConv"),
    Term("regret", r"\bCFR\+?|regret", r"\bCFR\+?|regrets?"),
    Term("abstraction", r"abstractions?", r"abstractions?"),
    Term("node-locking", r"node[- ]lock(?:ing|ed)?", r"node lock"),
    # Tournaments
    Term("icm", r"\bICM\b|Independent Chip Model", r"\bICM\b|Independent Chip Model"),
    Term("harville", r"(?:Malmuth-)?Harville", r"(?:Malmuth-)?Harville"),
]
TERM_IDS = [t.id for t in TERMS]

# Spans of a Markdown file that must not be changed: fenced blocks, HTML
# comments, the generated header, headings, inline code, inline maths,
# links and images, HTML tags, bare URLs.
_PROTECTED = re.compile(
    r"""
      ^[ \t]*```.*?^[ \t]*```                      # fenced block, indented or not
    | <!--.*?-->                                   # HTML comment
    | <!--\ BEGIN\ GENERATED.*?END\ GENERATED\ HEADER\ -->
    | ^\#.*?$                                      # heading
    | ^<summary>.*?$                               # collapsible title
    | `[^`\n]*`                                    # inline code
    | (?<![\\$])\$(?!\$)[^$\n]+?\$                 # inline maths
    | !?\[[^\]\n]*\]\([^)\n]*\)                    # link or image
    | <[^>\n]+>                                    # HTML tag
    | https?://\S+                                 # bare URL
    """,
    re.S | re.M | re.X,
)


def _free_spans(text: str) -> list[tuple[int, int]]:
    """The (start, end) spans of ``text`` that are plain prose."""
    spans, pos = [], 0
    for m in _PROTECTED.finditer(text):
        if m.start() > pos:
            spans.append((pos, m.start()))
        pos = max(pos, m.end())
    spans.append((pos, len(text)))
    return spans


def _body_start(text: str) -> int:
    """Index after the front matter and the generated header, if any."""
    end = text.find("<!-- END GENERATED HEADER -->")
    if end >= 0:
        return end
    if text.startswith("<!--\n+++"):
        return text.find("-->") + 3
    return 0


def glossary_target(path: Path, lang: str, root: Path | None = None) -> str:
    """Relative link from ``path`` to the glossary in ``lang``."""
    root = root or repo_root()
    return Path(os.path.relpath(root / GLOSSARY[lang], path.parent)).as_posix()


def _link_pattern(target_name: str, term_id: str) -> re.Pattern[str]:
    return re.compile(r"\]\((?:\.\./)*(?:docs/)?" + re.escape(target_name) + "#" + re.escape(term_id) + r"\)")


def _regex(term: Term, lang: str) -> re.Pattern[str]:
    return re.compile(r"(?<![\w-])(?:" + getattr(term, lang) + r")(?![\w])", re.I)


def _is_definition(text: str, m: re.Match[str]) -> bool:
    """True if ``m`` is a bold term in the first cell of a table row ("| **term** | meaning |")."""
    line_start = text.rfind("\n", 0, m.start()) + 1
    first_cell = text[line_start : text.find("|", line_start + 1)]
    return (
        first_cell.startswith("| ")
        and m.end() <= line_start + len(first_cell)
        and text[m.start() - 2 : m.start()] == "**"
        and text[m.end() : m.end() + 2] == "**"
    )


def _first_free_match(text: str, term: Term, lang: str, start: int) -> re.Match[str] | None:
    """Where to link ``term``: its definition in a "words to know" table, else its first mention."""
    rx = _regex(term, lang)
    first = None
    for a, b in _free_spans(text):
        if b <= start:
            continue
        for m in rx.finditer(text, max(a, start), b):
            if _is_definition(text, m):
                return m
            first = first or m
    return first


def unlinked_terms(text: str, lang: str) -> list[str]:
    """Ids of notions ``text`` mentions in prose without ever linking to them."""
    name = Path(GLOSSARY[lang]).name
    start = _body_start(text)
    return [
        t.id
        for t in TERMS
        if not _link_pattern(name, t.id).search(text) and _first_free_match(text, t, lang, start)
    ]


def link_terms(text: str, lang: str, target: str) -> tuple[str, list[str]]:
    """Link the first prose mention of every notion not linked yet; return the text and the ids linked."""
    name = Path(GLOSSARY[lang]).name
    start = _body_start(text)
    linked = []
    for term in TERMS:
        if _link_pattern(name, term.id).search(text):
            continue
        m = _first_free_match(text, term, lang, start)
        if not m:
            continue
        a, b = m.span()
        word = text[a:b]
        if text[a - 2 : a] == "**" and text[b : b + 2] == "**":  # **bold term** -> [**bold term**](...)
            a, b, word = a - 2, b + 2, f"**{word}**"
        text = f"{text[:a]}[{word}]({target}#{term.id}){text[b:]}"
        linked.append(term.id)
    return text, linked


def linked_files(root: Path | None = None) -> dict[Path, str]:
    """Markdown files whose notions link to the glossary, with their language."""
    root = root or repo_root()
    files = {p: "en" for p in sorted((root / "claims").glob("*.md"))}
    files.update({p: "fr" for p in sorted((root / "claims" / "fr").glob("*.md")) if p.name != "README.md"})
    for name in ("docs/PROTOCOL.md", "docs/BENCHMARKS.md"):
        if (root / name).exists():
            files[root / name] = "en"
    return files


def glossary_anchors(path: Path) -> list[str]:
    return re.findall(r'<a id="([a-z0-9-]+)"></a>', path.read_text(encoding="utf-8"))


_ANY_GLOSSARY_LINK = re.compile(r"\[([^\]\n]*)\]\((?:\.\./)*(?:docs/)?(?:GLOSSARY|GLOSSAIRE)\.md#[a-z0-9-]+\)")


def strip_glossary_links(text: str) -> str:
    """``text`` with every glossary link replaced by its link text."""
    return _ANY_GLOSSARY_LINK.sub(r"\1", text)


def glossary_problems(root: Path | None = None) -> list[str]:
    """Glossaries out of step with TERMS, links to missing entries, notions mentioned but not linked."""
    root = root or repo_root()
    problems = []
    for lang, rel in GLOSSARY.items():
        path = root / rel
        if not path.exists():
            problems.append(f"{rel}: missing")
            continue
        anchors = [a for a in glossary_anchors(path) if not a.startswith("section-")]
        if sorted(anchors) != sorted(TERM_IDS):
            missing = sorted(set(TERM_IDS) - set(anchors))
            extra = sorted(set(anchors) - set(TERM_IDS))
            problems.append(f"{rel}: entries missing {missing}, entries not in glossary.TERMS {extra}")
    known = set(TERM_IDS) | {"section-probability", "section-variance", "section-data", "section-game-theory", "section-tournaments"}
    for path, lang in linked_files(root).items():
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(root).as_posix()
        for anchor in re.findall(r"\((?:\.\./)*(?:docs/)?(?:GLOSSARY|GLOSSAIRE)\.md#([^)]+)\)", text):
            if anchor not in known:
                problems.append(f"{rel}: link to unknown glossary entry #{anchor}")
        for term in unlinked_terms(text, lang):
            problems.append(f"{rel}: mentions '{term}' without linking it, run `python -m poker_claims_lab link`")
    return problems


def link_all(root: Path | None = None) -> dict[Path, list[str]]:
    """Add the missing glossary links to every linked file; return what was linked where."""
    root = root or repo_root()
    done = {}
    for path, lang in linked_files(root).items():
        text = path.read_text(encoding="utf-8")
        new, ids = link_terms(text, lang, glossary_target(path, lang, root))
        if ids:
            path.write_text(new, encoding="utf-8")
            done[path] = ids
    return done
