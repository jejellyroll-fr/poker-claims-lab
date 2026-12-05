"""Generate the readable header of each claim sheet, in English and in French.

GitHub does not render TOML front matter: left visible, it shows up as a
wall of ``key = value`` text. Sheets therefore keep their front matter in
an HTML comment, and this module writes a header between two markers right
after it: title, coloured verdict and review badges, the claim in a quote,
a summary card (scope, method, evidence, references) and the assumptions.

French translations live in ``claims/fr/<ID>.md``. Their front matter holds
only the translated texts (title, claim, scope, method, assumptions) and
``source``, a fingerprint of the English sheet they translate. Status,
review, evidence and references always come from the English sheet, so
the two versions cannot disagree on them. ``claims/fr/README.md`` (the
French index) is generated too.

``python -m poker_claims_lab render`` rewrites the headers and the index;
``python -m poker_claims_lab check`` fails if one is out of date, if an
English sheet has no French version, or if an English sheet changed since
its translation (its fingerprint no longer matches ``source``).

The glossaries (``docs/GLOSSARY.md``, ``docs/GLOSSAIRE.md``) end with a
generated table of the sheets that link to each notion; ``render`` keeps it
up to date too (see ``glossary.py``).
"""

from __future__ import annotations

import hashlib
import re
import tomllib
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote

from .glossary import GLOSSARY, strip_glossary_links
from .claims import STATUSES, Claim, ClaimFormatError, front_matter_bounds, load_claims, parse_claim, repo_root

BEGIN = "<!-- BEGIN GENERATED HEADER: edit the front matter above, then run `python -m poker_claims_lab render` -->"
END = "<!-- END GENERATED HEADER -->"

#: Badge colour and emoji of each verdict.
STATUS_STYLE = {
    "open": ("8c959f", "⚪"),
    "conditional": ("bf8700", "🟠"),
    "counterexample": ("cf222e", "🔴"),
    "supported": ("1a7f37", "🟢"),
    "refuted": ("82071e", "⛔"),
}
REVIEW_COLOUR = {"unreviewed": "8c959f", "in-review": "0969da", "reviewed": "1a7f37"}

#: Everything the header says, per language.
TEXT = {
    "en": {
        "status": {
            "open": "Open",
            "conditional": "Conditional",
            "counterexample": "Counter-example",
            "supported": "Supported",
            "refuted": "Refuted",
        },
        "status_meaning": STATUSES,
        "review": {"unreviewed": "unreviewed", "in-review": "in review", "reviewed": "reviewed"},
        "review_meaning": {
            "unreviewed": "not yet checked by a second contributor",
            "in-review": "being checked by a second contributor",
            "reviewed": "checked by a contributor other than its author",
        },
        "badge_verdict": "verdict",
        "badge_review": "review",
        "back": "← all claims",
        "protocol": "how verdicts are reached",
        "claim": "Claim under test",
        "verdict": "Verdict",
        "review_word": "Review",
        "glance": "At a glance",
        "scope": "Scope",
        "method": "Method",
        "evidence": "Evidence",
        "references": "References",
        "none": "none yet",
        "assumptions": "Assumptions the verdict depends on",
        "other": "🇫🇷 Version française",
        "glossary": "📘 glossary",
    },
    "fr": {
        "status": {
            "open": "Ouvert",
            "conditional": "Conditionnel",
            "counterexample": "Contre-exemple",
            "supported": "Étayé",
            "refuted": "Réfuté",
        },
        "status_meaning": {
            "open": "Pas encore évalué : les outils ou les données manquent encore.",
            "conditional": "Vrai seulement sous les hypothèses listées dans la fiche.",
            "counterexample": "Un contre-exemple reproductible réfute l'affirmation telle qu'elle est formulée.",
            "supported": "Une preuve ou des résultats répliqués étayent l'affirmation dans son champ.",
            "refuted": "Les résultats contredisent l'affirmation sur tout son champ.",
        },
        "review": {"unreviewed": "non relue", "in-review": "en relecture", "reviewed": "relue"},
        "review_meaning": {
            "unreviewed": "pas encore vérifiée par un second contributeur",
            "in-review": "en cours de vérification par un second contributeur",
            "reviewed": "vérifiée par un contributeur autre que son auteur",
        },
        "badge_verdict": "verdict",
        "badge_review": "relecture",
        "back": "← toutes les fiches",
        "protocol": "comment les verdicts sont établis (en anglais)",
        "claim": "Affirmation testée",
        "verdict": "Verdict",
        "review_word": "Relecture",
        "glance": "En bref",
        "scope": "Champ",
        "method": "Méthode",
        "evidence": "Preuves",
        "references": "Références",
        "none": "aucune pour l'instant",
        "assumptions": "Hypothèses dont dépend le verdict",
        "other": "🇬🇧 English version",
        "glossary": "📘 glossaire",
    },
}

TRANSLATION_FIELDS = ("id", "source", "title", "claim", "scope", "method", "assumptions")


@dataclass(frozen=True)
class Translation:
    id: str
    source: str
    title: str
    claim: str
    scope: str
    method: str
    assumptions: list[str]
    body: str = ""


def _badge(label: str, message: str, colour: str) -> str:
    def esc(s: str) -> str:
        return quote(s.replace("-", "--").replace("_", "__").replace(" ", "_"), safe="")

    url = f"https://img.shields.io/badge/{esc(label)}-{esc(message)}-{colour}?style=for-the-badge"
    return f'<img alt="{label}: {message}" src="{url}">'


def short_label(authors: str) -> str:
    """'Brown, N., & Sandholm, T.' -> 'Brown & Sandholm'; three or more -> 'X et al.'."""
    initials = re.compile(r"^(?:[A-Z]\.\s?)+$")
    names = [t.strip().removeprefix("& ").strip() for t in authors.split(", ")]
    surnames = [n for n in names if n and not initials.match(n)]
    if len(surnames) == 1:
        return surnames[0]
    if len(surnames) == 2:
        return f"{surnames[0]} & {surnames[1]}"
    return f"{surnames[0]} et al."


def load_references(path: Path | None = None) -> dict[str, tuple[str, str]]:
    """Map each key of docs/REFERENCES.md to ``(short citation, URL)``."""
    path = path or repo_root() / "docs" / "REFERENCES.md"
    refs = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*`([a-z0-9]+)`\s*\|\s*(.+?)\s*\((\d{4})\)\..*?(https://\S+?)\s*\|\s*$", line)
        if m:
            key, authors, year, url = m.groups()
            refs[key] = (f"{short_label(authors)} ({year})", url)
    return refs


# --------------------------------------------------------------------------
# Splitting a sheet into front matter, generated header and hand-written body
# --------------------------------------------------------------------------


def _split(text: str, path: Path | None = None) -> tuple[list[str], str]:
    """Front-matter lines (``+++`` to ``+++``) and the body without the generated header."""
    lines = text.splitlines()
    start, end, body_start = front_matter_bounds(lines, f"{path}: " if path else "")
    body = "\n".join(lines[body_start:]).strip("\n")
    if body.lstrip().startswith(BEGIN.split(":")[0]):
        stop = body.find(END)
        if stop < 0:
            raise ClaimFormatError(f"{path}: generated header has no end marker")
        body = body[stop + len(END) :]
    return lines[start : end + 1], body.strip("\n")


def fingerprint(english_text: str) -> str:
    """Fingerprint of an English sheet: its front matter and hand-written body.

    The generated header is left out, so re-rendering does not change it.
    """
    front, body = _split(english_text)
    body = strip_glossary_links(body)  # adding a glossary link needs no new translation
    return hashlib.sha256(("\n".join(front) + "\n" + body).encode("utf-8")).hexdigest()[:12]


def parse_translation(text: str, path: Path | None = None) -> Translation:
    where = f"{path}: " if path else ""
    front, body = _split(text, path)
    try:
        meta = tomllib.loads("\n".join(front[1:-1]))
    except tomllib.TOMLDecodeError as exc:
        raise ClaimFormatError(f"{where}invalid TOML front matter: {exc}") from exc
    missing = [f for f in TRANSLATION_FIELDS if f not in meta]
    unknown = sorted(set(meta) - set(TRANSLATION_FIELDS))
    if missing or unknown:
        raise ClaimFormatError(f"{where}missing fields {missing}, unknown fields {unknown}")
    return Translation(**meta, body=body)


# --------------------------------------------------------------------------
# Headers
# --------------------------------------------------------------------------


def render_header(claim: Claim, refs: dict[str, tuple[str, str]], lang: str = "en",
                  texts: Translation | None = None, has_other: bool = False) -> str:
    """Header of ``claim`` in ``lang``; ``texts`` holds the translated fields for French."""
    t = TEXT[lang]
    src = texts if texts is not None else claim
    up = "../" if lang == "en" else "../../"
    colour, emoji = STATUS_STYLE[claim.status]
    label = t["status"][claim.status]
    review = t["review"][claim.review]
    evidence = " · ".join(f"[`{e}`]({up}{e})" for e in claim.evidence) or t["none"]
    references = " · ".join(f"[{refs[r][0]}]({refs[r][1]})" if r in refs else f"`{r}`" for r in claim.references) or "—"
    assumptions = "\n".join(f"{i}. {a}" for i, a in enumerate(src.assumptions, 1))
    back = "../README.md#the-corpus" if lang == "en" else "README.md"
    links = f"[{t['back']}]({back}) · [{t['protocol']}]({up}docs/PROTOCOL.md) · [{t['glossary']}]({up}{GLOSSARY[lang]})"
    if has_other:
        links += f" · [{t['other']}]({'fr/' if lang == 'en' else '../'}{claim.id}.md)"
    return "\n".join(
        [
            BEGIN,
            '<div align="center">',
            "",
            f"# {claim.id} · {src.title}",
            "",
            f"{_badge(t['badge_verdict'], label, colour)} {_badge(t['badge_review'], review, REVIEW_COLOUR[claim.review])}",
            "",
            links,
            "",
            "</div>",
            "",
            f"> 💬 **{t['claim']}**",
            ">",
            f"> *{src.claim}*",
            "",
            f"**{t['verdict']} :** {emoji} **{label}**. {t['status_meaning'][claim.status]} "
            f"**{t['review_word']} :** {review}, {t['review_meaning'][claim.review]}."
            if lang == "fr"
            else f"**{t['verdict']}:** {emoji} **{label}**. {t['status_meaning'][claim.status]} "
            f"**{t['review_word']}:** {review}, {t['review_meaning'][claim.review]}.",
            "",
            f"| 🗂️ **{t['glance']}** | |",
            "| :-- | :-- |",
            f"| 🎯 **{t['scope']}** | {src.scope} |",
            f"| 🧪 **{t['method']}** | {src.method} |",
            f"| 📂 **{t['evidence']}** | {evidence} |",
            f"| 📚 **{t['references']}** | {references} |",
            "",
            "<details>",
            f"<summary>📌 <b>{t['assumptions']}</b> ({len(src.assumptions)})</summary>",
            "",
            assumptions,
            "",
            "</details>",
            "",
            END,
        ]
    )


def render_sheet(text: str, refs: dict[str, tuple[str, str]], path: Path | None = None, has_other: bool = False) -> str:
    """Return an English sheet with commented front matter and an up-to-date header."""
    claim = parse_claim(text, path)
    front, body = _split(text, path)
    header = render_header(claim, refs, "en", has_other=has_other)
    return "\n".join(["<!--", *front, "-->"]) + "\n" + header + "\n\n" + body + "\n"


def render_translation(text: str, claim: Claim, refs: dict[str, tuple[str, str]], path: Path | None = None) -> str:
    """Return a French sheet with commented front matter and an up-to-date header."""
    tr = parse_translation(text, path)
    front, body = _split(text, path)
    header = render_header(claim, refs, "fr", texts=tr, has_other=True)
    return "\n".join(["<!--", *front, "-->"]) + "\n" + header + "\n\n" + body + "\n"


# --------------------------------------------------------------------------
# French index
# --------------------------------------------------------------------------


def render_french_index(claims: list[Claim], translations: dict[str, Translation]) -> str:
    t = TEXT["fr"]
    order = {c.id: i for i, c in enumerate(_readme_order(claims))}
    rows = []
    for c in sorted(claims, key=lambda c: order.get(c.id, len(order))):
        if c.id in translations:
            _, emoji = STATUS_STYLE[c.status]
            rows.append(f"| [{c.id}]({c.id}.md) | {translations[c.id].title} | {emoji} {t['status'][c.status].lower()} |")
    legend = "\n".join(
        f"| {STATUS_STYLE[s][1]} {t['status'][s].lower()} | {t['status_meaning'][s]} |"
        for s in ("counterexample", "conditional", "open", "supported", "refuted")
    )
    return "\n".join(
        [
            "<!-- Generated by `python -m poker_claims_lab render`: do not edit by hand. -->",
            '<div align="center">',
            "",
            "# poker-claims-lab · fiches en français",
            "",
            "**Des affirmations aux preuves.** [🇬🇧 English version](../../README.md#the-corpus) · [📘 glossaire des notions mathématiques](../../docs/GLOSSAIRE.md)",
            "",
            "</div>",
            "",
            "Chaque fiche prend une affirmation de stratégie au poker, la formule comme",
            "une hypothèse neutre, puis la teste : par le calcul exact sur de petits jeux,",
            "par des modèles en formule fermée, ou par des simulations reproductibles.",
            "Elle ne juge jamais les personnes, seulement les idées.",
            "",
            "> [!NOTE]",
            "> La version **anglaise** fait référence : le statut, la relecture, les",
            "> preuves et les références de chaque fiche française viennent",
            "> automatiquement de la fiche anglaise, et un test signale toute fiche",
            "> anglaise modifiée depuis sa traduction. Les nombres utilisent le point",
            "> décimal (0.25), comme les scripts qui les produisent.",
            "",
            "## 🗂️ Les fiches",
            "",
            "| fiche | affirmation | verdict |",
            "| --- | --- | --- |",
            *rows,
            "",
            "## 🎨 Ce que veulent dire les verdicts",
            "",
            "| verdict | signification |",
            "| --- | --- |",
            legend,
            "",
            "## 🧭 Comment lire une fiche",
            "",
            "Toutes les fiches suivent le même plan, pensé pour un débutant :",
            "",
            "```mermaid",
            "flowchart LR",
            '    A["💬 Affirmation<br/>testée"] --> B["💡 En une<br/>minute"]',
            '    B --> C["📖 Les mots<br/>à connaître"]',
            '    C --> D["🧮 Les maths<br/>(preuves dépliables)"]',
            '    D --> E["📊 Les résultats<br/>tableaux, schémas,<br/>graphiques"]',
            '    E --> F["⚖️ Verdict"]',
            '    F --> G["🔁 Reproduire<br/>chaque nombre"]',
            "    classDef info fill:#ddf4ff,stroke:#0969da,color:#0d1117",
            "    classDef warn fill:#fff8c5,stroke:#bf8700,color:#0d1117",
            "    class A,B,C,D,E,G info",
            "    class F warn",
            "```",
            "",
            "Chaque nombre cité vient d'un script du dossier `examples/` ou d'un test,",
            "et un test le vérifie : une fiche ne peut pas s'écarter de ses preuves.",
            "",
        ]
    )


def _readme_order(claims: list[Claim]) -> list[Claim]:
    """Claims in the order of the README's corpus table (then the rest)."""
    readme = (repo_root() / "README.md").read_text(encoding="utf-8")
    ids = re.findall(r"^\| \[([A-Z]+-\d{3})\]", readme, flags=re.M)
    by_id = {c.id: c for c in claims}
    return [by_id[i] for i in ids if i in by_id] + [c for c in claims if c.id not in ids]


# --------------------------------------------------------------------------
# Whole repository
# --------------------------------------------------------------------------


def expected_files(root: Path | None = None) -> dict[Path, str]:
    """Every generated file and the content render would give it."""
    root = root or repo_root()
    cdir, fdir = root / "claims", root / "claims" / "fr"
    refs = load_references(root / "docs" / "REFERENCES.md")
    claims = {c.id: c for c in load_claims(cdir)}
    out: dict[Path, str] = {}
    translations: dict[str, Translation] = {}
    for p in sorted(fdir.glob("*.md")) if fdir.exists() else []:
        if p.name == "README.md":
            continue
        if p.stem not in claims:
            raise ClaimFormatError(f"{p}: no English sheet claims/{p.stem}.md")
        text = p.read_text(encoding="utf-8")
        translations[p.stem] = parse_translation(text, p)
        out[p] = render_translation(text, claims[p.stem], refs, p)
    for cid, claim in claims.items():
        out[claim.path] = render_sheet(claim.path.read_text(encoding="utf-8"), refs, claim.path, cid in translations)
    if translations:
        out[fdir / "README.md"] = render_french_index(list(claims.values()), translations)
    for lang, rel in GLOSSARY.items():
        path = root / rel
        if path.exists():
            folder = fdir if lang == "fr" else cdir
            sheets = {p.stem: t for p, t in out.items() if p.parent == folder and p.name != "README.md"}
            out[path] = render_glossary_usage(path.read_text(encoding="utf-8"), sheets, lang)
    return out


USAGE_BEGIN = "<!-- BEGIN GENERATED USAGE -->"
USAGE_END = "<!-- END GENERATED USAGE -->"


def render_glossary_usage(glossary: str, sheets: dict[str, str], lang: str) -> str:
    """Rewrite the table, at the end of a glossary, of the sheets linking to each notion."""
    if USAGE_BEGIN not in glossary or USAGE_END not in glossary:
        raise ClaimFormatError(f"{GLOSSARY[lang]}: missing {USAGE_BEGIN} / {USAGE_END}")
    name = Path(GLOSSARY[lang]).name
    folder = "../claims/" if lang == "en" else "../claims/fr/"
    titles = dict(re.findall(r'<a id="([a-z0-9-]+)"></a>\n### (.+)', glossary))
    head = "| notion | sheets |" if lang == "en" else "| notion | fiches |"
    rows = [head, "| --- | --- |"]
    for anchor in titles:
        users = sorted(i for i, text in sheets.items() if f"{name}#{anchor})" in text)
        cell = " · ".join(f"[{i}]({folder}{i}.md)" for i in users) or "—"
        rows.append(f"| [{titles[anchor]}](#{anchor}) | {cell} |")
    start = glossary.index(USAGE_BEGIN) + len(USAGE_BEGIN)
    return glossary[:start] + "\n" + "\n".join(rows) + "\n" + glossary[glossary.index(USAGE_END):]


def translation_problems(root: Path | None = None) -> list[str]:
    """Missing translations, mismatched ids or assumption counts, outdated translations."""
    root = root or repo_root()
    fdir = root / "claims" / "fr"
    problems = []
    for claim in load_claims(root / "claims"):
        p = fdir / f"{claim.id}.md"
        if not p.exists():
            problems.append(f"{claim.id}: no French version claims/fr/{claim.id}.md")
            continue
        tr = parse_translation(p.read_text(encoding="utf-8"), p)
        if tr.id != claim.id:
            problems.append(f"claims/fr/{p.name}: id {tr.id!r} does not match the file name")
        if len(tr.assumptions) != len(claim.assumptions):
            problems.append(f"claims/fr/{p.name}: {len(tr.assumptions)} assumptions, the English sheet has {len(claim.assumptions)}")
        current = fingerprint(claim.path.read_text(encoding="utf-8"))
        if tr.source != current:
            problems.append(
                f"claims/fr/{p.name}: the English sheet changed since this translation; "
                f"update the French text, then set source = \"{current}\""
            )
        if not tr.body:
            problems.append(f"claims/fr/{p.name}: the Markdown body is empty")
    return problems


def stale_files(root: Path | None = None) -> list[Path]:
    """Generated files (headers, French index) that are not what render would write."""
    return [p for p, text in expected_files(root).items() if not p.exists() or p.read_text(encoding="utf-8") != text]


def render_all(root: Path | None = None) -> list[Path]:
    """Rewrite every stale generated file; return the paths changed."""
    changed = []
    for p, text in expected_files(root).items():
        if not p.exists() or p.read_text(encoding="utf-8") != text:
            p.write_text(text, encoding="utf-8")
            changed.append(p)
    return changed
