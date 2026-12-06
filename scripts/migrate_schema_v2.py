"""One-shot migration of the claim corpus to metadata schema 2 (issue #19).

Run once from the repository root, then ``python -m poker_claims_lab render``:

    python scripts/migrate_schema_v2.py

The migration is idempotent: sheets that already carry ``schema = 2`` are
left alone. It keeps every existing field and body, splits the old ``status``
into ``outcome`` + ``evidence_types`` + ``maturity``, and adds the
``quantifier``, ``strongest_form`` and ``weaker_forms`` fields that issue #29
asked for. French sheets get the translated prose fields and their
``source`` fingerprint is recomputed from the migrated English sheet.

The per-claim values below were written by hand from each sheet's argument;
they are the substance of the migration, not an automatic derivation.
"""

from __future__ import annotations

import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from poker_claims_lab.claims import front_matter_bounds  # noqa: E402
from poker_claims_lab.render import fingerprint  # noqa: E402

#: old status -> (outcome, leader evidence types, maturity)
OLD_STATUS = {
    "open": ("not-assessed", [], "exploratory"),
    "conditional": ("conditional", ["proof"], "provisional"),
    "counterexample": ("contradicted", ["proof", "counterexample"], "provisional"),
    "supported": ("supported", ["proof"], "provisional"),
    "refuted": ("contradicted", ["proof", "empirical"], "provisional"),
}

CLAIMS = {
    "EV-001": dict(
        quantifier="universal",
        strongest_form="Whenever the opponent's calling range is priced badly (it calls with less equity than pot odds require), betting earns more than checking.",
        weaker_forms=[
            "Betting earns more than checking only when the pot share won by folding exceeds the equity lost on the called branch; a bad price is not sufficient on its own."
        ],
        model_validity="exact",
        fr_strongest="Chaque fois que la range adverse est mal tarifée (elle suit avec moins d'équité que ne l'exigent les cotes du pot), miser rapporte plus que checker.",
        fr_weaker=[
            "Miser rapporte plus que checker seulement quand la part de pot gagnée en faisant coucher l'adversaire dépasse l'équité perdue quand il suit ; une cote défavorable ne suffit pas à elle seule."
        ],
    ),
    "EV-002": dict(
        quantifier="universal",
        strongest_form="A bet made to protect a made hand is profitable whenever the opponent would fold a hand that could outdraw it.",
        weaker_forms=[
            "A protection bet adds expected value only when the fold-equity gain exceeds the loss incurred when the opponent calls."
        ],
        evidence_types=["proof", "simulation"],
        model_validity="exact",
        fr_strongest="Une mise de protection est rentable chaque fois que l'adversaire coucherait une main capable de passer devant.",
        fr_weaker=[
            "Une mise de protection n'ajoute de l'espérance de gain que si le gain d'équité refusée dépasse la perte subie quand l'adversaire suit."
        ],
    ),
    "EV-003": dict(
        quantifier="universal",
        strongest_form="If the opponent can call the bet profitably, the bet has no value.",
        weaker_forms=[
            "A profitable call for the opponent only bounds the bet's gain from below: the bet can still earn through the equity it denies, and it breaks even only when the call's expected value is exactly zero."
        ],
        model_validity="exact",
        fr_strongest="Si l'adversaire peut suivre la mise de façon rentable, la mise n'a aucune valeur.",
        fr_weaker=[
            "Une suivante rentable pour l'adversaire borne seulement le gain de la mise par le bas : la mise peut rester rentable par l'équité qu'elle refuse, et elle n'est nulle que si l'espérance de la suivante est exactement nulle."
        ],
    ),
    "EQ-001": dict(
        quantifier="universal",
        strongest_form="A hand's raw equity alone determines whether it can be played profitably.",
        weaker_forms=[
            "Equity is one input among several: realisation, position, fold equity, stack depth and the opponent's range also decide playability."
        ],
        model_validity="simulated",
        fr_strongest="L'équité brute d'une main détermine à elle seule si elle peut être jouée de façon rentable.",
        fr_weaker=[
            "L'équité n'est qu'une donnée parmi d'autres : réalisation, position, équité refusée, profondeur de tapis et range adverse décident aussi de la jouabilité."
        ],
    ),
    "GTO-001": dict(
        quantifier="universal",
        strongest_form="A GTO strategy maximises expected winnings against every opponent.",
        weaker_forms=[
            "Equilibrium play maximises the worst case (the security value) in two-player zero-sum games; a best response to a known, exploitable opponent can earn more."
        ],
        model_validity="exact",
        fr_strongest="Une stratégie GTO maximise le gain espéré contre n'importe quel adversaire.",
        fr_weaker=[
            "Le jeu d'équilibre maximise le pire cas (la valeur de sécurité) dans les jeux à deux joueurs et à somme nulle ; une meilleure réponse à un adversaire connu et exploitable peut rapporter davantage."
        ],
    ),
    "GTO-002": dict(
        quantifier="universal",
        strongest_form="A solver's recommended play is a best response to the opponents actually faced, and its guarantees transfer from the solver's game to the real one.",
        weaker_forms=[
            "In a two-player zero-sum (or constant-sum) game, an exact Nash equilibrium gives each player a floor equal to the game value, and an approximate one a floor of at least the value minus that player's own negative regret, both measured inside the solver's game.",
            "Against opponents whose deviations are unknown, equilibrium play is the safe default; a best response can earn more only when the deviation is estimated reliably.",
        ],
        evidence_types=["proof", "counterexample", "simulation"],
        model_validity="mixed",
        subclaims=[
            dict(
                id="GTO-002-a",
                statement="In a finite two-player zero-sum game, an exact Nash equilibrium is a pair of mutual best responses, and each equilibrium strategy guarantees the game value.",
                quantifier="universal",
                outcome="supported",
                evidence_types=["proof"],
            ),
            dict(
                id="GTO-002-b",
                statement="An approximate equilibrium guarantees each player at least the game value minus that player's own unilateral regret; it is not, in general, a best response to the other player's strategy.",
                quantifier="universal",
                outcome="supported",
                evidence_types=["proof", "counterexample"],
            ),
            dict(
                id="GTO-002-c",
                statement="Equilibrium play is the most profitable play against every opponent.",
                quantifier="universal",
                outcome="contradicted",
                evidence_types=["counterexample", "proof"],
            ),
            dict(
                id="GTO-002-d",
                statement="The equilibrium guarantee extends to games with three or more players, or with rake.",
                quantifier="universal",
                outcome="contradicted",
                evidence_types=["counterexample"],
            ),
        ],
        fr_strongest="Le coup recommandé par un solveur est une meilleure réponse aux adversaires réellement affrontés, et ses garanties se transfèrent du jeu du solveur au jeu réel.",
        fr_weaker=[
            "Dans un jeu fini à deux joueurs et à somme nulle (ou constante), un équilibre de Nash exact donne à chaque joueur un plancher égal à la valeur du jeu, et une approximation un plancher d'au moins la valeur moins le regret unilatéral de ce joueur, tous deux mesurés dans le jeu du solveur.",
            "Face à des adversaires dont les écarts sont inconnus, le jeu d'équilibre est le choix sûr ; une meilleure réponse ne rapporte davantage que si l'écart est estimé de façon fiable.",
        ],
        fr_subclaims={
            "GTO-002-a": "Dans un jeu fini à deux joueurs et à somme nulle, un équilibre de Nash exact est une paire de meilleures réponses mutuelles, et chaque stratégie d'équilibre garantit la valeur du jeu.",
            "GTO-002-b": "Un équilibre approché garantit à chaque joueur au moins la valeur du jeu moins son propre regret unilatéral ; ce n'est en général pas une meilleure réponse à la stratégie de l'autre joueur.",
            "GTO-002-c": "Le jeu d'équilibre est le jeu le plus rentable contre n'importe quel adversaire.",
            "GTO-002-d": "La garantie d'équilibre s'étend aux jeux à trois joueurs ou plus, ou avec rake.",
        },
    ),
    "GTO-003": dict(
        quantifier="comparative",
        strongest_form="Rounding an equilibrium's mixed frequencies onto a coarser grid costs no expected value against that equilibrium's opponent.",
        weaker_forms=[
            "The cost is zero only where the player is indifferent between actions; elsewhere it is second order in the rounding error, and first order when the deviation crosses a best-response boundary."
        ],
        model_validity="exact",
        fr_strongest="Arrondir les fréquences mixtes d'un équilibre sur une grille plus grossière ne coûte aucune espérance de gain face à l'adversaire de cet équilibre.",
        fr_weaker=[
            "Le coût est nul seulement là où le joueur est indifférent entre les actions ; ailleurs il est du second ordre dans l'erreur d'arrondi, et du premier ordre quand l'écart franchit une frontière de meilleure réponse."
        ],
    ),
    "EXP-001": dict(
        quantifier="universal",
        strongest_form="Any deviation from equilibrium play can be exploited and therefore loses expected value.",
        weaker_forms=[
            "A deviation loses only if the opponent finds its best response; against an opponent who does not, a deviation can gain, which is what exploiting means."
        ],
        evidence_types=["proof", "simulation"],
        model_validity="exact",
        fr_strongest="Tout écart au jeu d'équilibre est exploitable et fait donc perdre de l'espérance de gain.",
        fr_weaker=[
            "Un écart ne fait perdre que si l'adversaire trouve sa meilleure réponse ; face à un adversaire qui ne la trouve pas, l'écart peut rapporter, et c'est précisément ce que signifie exploiter."
        ],
    ),
    "STAT-001": dict(
        quantifier="prevalence",
        strongest_form="Profits are concentrated — about 20 % of players hold about 80 % of them — and that concentration is evidence of skill differences.",
        weaker_forms=[
            "Concentration of profits appears without any skill when per-hand variance or sample size differs across players; concentration alone cannot identify skill."
        ],
        model_validity="simulated",
        fr_strongest="Les profits sont concentrés — environ 20 % des joueurs en détiennent environ 80 % — et cette concentration prouve des différences de compétence.",
        fr_weaker=[
            "La concentration des profits apparaît sans aucune compétence quand la variance par main ou la taille d'échantillon diffère entre joueurs ; la concentration seule ne permet pas d'identifier la compétence."
        ],
    ),
    "STAT-002": dict(
        quantifier="comparative",
        strongest_form="After a few thousand hands, the confidence interval of a player's winrate is narrow enough to tell whether they are a winner.",
        weaker_forms=[
            "The interval narrows like the square root of the number of hands: a few thousand hands bound a winrate only to several bb/100, which settles nothing about small edges."
        ],
        evidence_types=["proof", "simulation"],
        model_validity="approximate",
        fr_strongest="Après quelques milliers de mains, l'intervalle de confiance du winrate est assez étroit pour dire si un joueur est gagnant.",
        fr_weaker=[
            "L'intervalle se resserre comme la racine carrée du nombre de mains : quelques milliers de mains ne bornent le winrate qu'à plusieurs bb/100, ce qui ne tranche rien sur les petits avantages."
        ],
    ),
    "STAT-003": dict(
        quantifier="universal",
        strongest_form="Over a large enough number of hands, variance stops mattering and results converge to the expectation.",
        weaker_forms=[
            "Relative swings shrink like one over the square root of the number of hands, but absolute swings in chips grow; no finite sample removes variance."
        ],
        evidence_types=["proof", "simulation"],
        model_validity="exact",
        fr_strongest="Sur un nombre de mains suffisamment grand, la variance cesse de compter et les résultats convergent vers l'espérance.",
        fr_weaker=[
            "Les écarts relatifs diminuent comme un sur la racine carrée du nombre de mains, mais les écarts absolus en jetons augmentent ; aucun échantillon fini ne supprime la variance."
        ],
    ),
    "STAT-004": dict(
        quantifier="prevalence",
        strongest_form="About 20 % of spots generate about 80 % of a player's expected value, for any player, taxonomy and reference policy.",
        weaker_forms=[
            "Concentration is a quantity to measure, which depends on the player, the taxonomy and the reference policy; estimation noise alone inflates the apparent top-20 % share."
        ],
        model_validity="simulated",
        fr_strongest="Environ 20 % des spots génèrent environ 80 % de l'espérance de gain d'un joueur, quel que soit le joueur, la taxonomie et la politique de référence.",
        fr_weaker=[
            "La concentration est une grandeur à mesurer, qui dépend du joueur, de la taxonomie et de la politique de référence ; le seul bruit d'estimation gonfle la part apparente des 20 % du haut."
        ],
    ),
    "STAT-005": dict(
        quantifier="prevalence",
        strongest_form="About 20 % of spots account for about 80 % of a player's recoverable EV loss, and the most frequent spots should therefore be studied first.",
        weaker_forms=[
            "Impact equals frequency times loss per occurrence; study priority also depends on the recoverable share and the study time, and frequency alone does not rank impact."
        ],
        model_validity="simulated",
        subclaims=[
            dict(
                id="STAT-005-a",
                statement="About 20 % of spots account for about 80 % of recoverable EV loss.",
                quantifier="prevalence",
                outcome="not-assessed",
                evidence_types=[],
                note="Needs an authorised, pre-registered hand-history study (issue #27).",
            ),
            dict(
                id="STAT-005-b",
                statement="The most frequent spots should be studied first.",
                quantifier="universal",
                outcome="contradicted",
                evidence_types=["counterexample", "proof"],
                note="Impact depends on loss per occurrence as well as frequency.",
            ),
        ],
        fr_strongest="Environ 20 % des spots représentent environ 80 % de la perte d'EV récupérable d'un joueur, et les spots les plus fréquents doivent donc être étudiés en premier.",
        fr_weaker=[
            "L'impact vaut fréquence fois perte par occurrence ; la priorité d'étude dépend aussi de la part récupérable et du temps d'étude, et la fréquence seule ne classe pas l'impact."
        ],
        fr_subclaims={
            "STAT-005-a": "Environ 20 % des spots représentent environ 80 % de la perte d'EV récupérable.",
            "STAT-005-b": "Les spots les plus fréquents doivent être étudiés en premier.",
        },
    ),
    "HEUR-001": dict(
        quantifier="methodological",
        strongest_form="A poker heuristic that performs well on the spots it was designed for generalises to unseen spots within a pre-registered economic margin.",
        weaker_forms=[],
        model_validity="approximate",
        fr_strongest="Une heuristique de poker qui marche sur les spots pour lesquels elle a été conçue se généralise à des spots inédits, à l'intérieur d'une marge économique préenregistrée.",
        fr_weaker=[],
    ),
    "ICM-001": dict(
        quantifier="universal",
        strongest_form="ICM gives the true monetary value of a tournament stack in every situation.",
        weaker_forms=[
            "ICM values a stack only under its proportional-finish assumptions; it ignores skill, position, blinds and future play, so it is a model of the money, not the money."
        ],
        model_validity="approximate",
        fr_strongest="L'ICM donne la vraie valeur monétaire d'un tapis de tournoi dans toutes les situations.",
        fr_weaker=[
            "L'ICM ne valorise un tapis que sous ses hypothèses d'arrivées proportionnelles ; elle ignore la compétence, la position, les blindes et le jeu futur : c'est un modèle de l'argent, pas l'argent."
        ],
    ),
    "COMPLEX-001": dict(
        quantifier="comparative",
        strongest_form="The more complex a game variant is (more betting options, deeper stacks, more players), the larger the edge available to the better player.",
        weaker_forms=[
            "Edge size depends on how often the opponent errs and on the value of each decision; complexity can add decisions while adding variance and shrinking each spot's value."
        ],
        model_validity="exact",
        fr_strongest="Plus une variante est complexe (plus d'options de mise, tapis plus profonds, plus de joueurs), plus l'avantage disponible pour le meilleur joueur est grand.",
        fr_weaker=[
            "La taille de l'avantage dépend de la fréquence des erreurs adverses et de la valeur de chaque décision ; la complexité peut ajouter des décisions tout en ajoutant de la variance et en réduisant la valeur de chaque spot."
        ],
    ),
}

EN_ORDER = (
    "schema",
    "id",
    "title",
    "claim",
    "quantifier",
    "strongest_form",
    "weaker_forms",
    "scope",
    "assumptions",
    "method",
    "outcome",
    "evidence_types",
    "maturity",
    "model_validity",
    "external_validity",
    "evidence",
    "experiments",
    "references",
    "review",
    "subclaims",
)
FR_ORDER = (
    "id",
    "source",
    "title",
    "claim",
    "strongest_form",
    "weaker_forms",
    "scope",
    "method",
    "assumptions",
    "subclaims",
)


def esc(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def dump(meta: dict, order: tuple[str, ...]) -> str:
    lines: list[str] = []
    for key in order:
        if key not in meta:
            continue
        value = meta[key]
        if isinstance(value, bool) or value is None:
            continue
        if isinstance(value, int):
            lines.append(f"{key} = {value}")
        elif isinstance(value, str):
            lines.append(f'{key} = "{esc(value)}"')
        elif isinstance(value, list) and all(isinstance(v, str) for v in value):
            if not value:
                lines.append(f"{key} = []")
                continue
            lines.append(f"{key} = [")
            lines.extend(f'  "{esc(v)}",' for v in value)
            lines.append("]")
        elif isinstance(value, list) and all(isinstance(v, dict) for v in value):
            for sub in value:
                lines.append("")
                lines.append("[[subclaims]]")
                for skey, sval in sub.items():
                    if isinstance(sval, list):
                        inner = ", ".join(f'"{esc(v)}"' for v in sval)
                        lines.append(f"{skey} = [{inner}]")
                    else:
                        lines.append(f'{skey} = "{esc(sval)}"')
    return "\n".join(lines)


def split(text: str) -> tuple[dict, list[str], str]:
    lines = text.splitlines()
    start, end, body_start = front_matter_bounds(lines)
    meta = tomllib.loads("\n".join(lines[start + 1 : end]))
    return meta, lines, "\n".join(lines[body_start:]).strip("\n")


def main() -> int:
    migrated = 0
    for path in sorted((ROOT / "claims").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        meta, _, body = split(text)
        if meta.get("schema") == 2:
            continue
        spec = CLAIMS[meta["id"]]
        outcome, types, maturity = OLD_STATUS[meta["status"]]
        new = {
            "schema": 2,
            "id": meta["id"],
            "title": meta["title"],
            "claim": meta["claim"],
            "quantifier": spec["quantifier"],
            "strongest_form": spec["strongest_form"],
            "weaker_forms": spec["weaker_forms"],
            "scope": meta["scope"],
            "assumptions": meta["assumptions"],
            "method": meta["method"],
            "outcome": outcome,
            "evidence_types": spec.get("evidence_types", types),
            "maturity": spec.get("maturity", maturity),
            "model_validity": spec["model_validity"],
            "external_validity": spec.get("external_validity", "untested"),
            "evidence": meta["evidence"],
            "references": meta["references"],
            "review": meta["review"],
            "subclaims": spec.get("subclaims", []),
        }
        path.write_text("<!--\n+++\n" + dump(new, EN_ORDER) + "\n+++\n-->\n\n" + body + "\n", encoding="utf-8")
        migrated += 1

    for path in sorted((ROOT / "claims" / "fr").glob("*.md")):
        if path.name == "README.md":
            continue
        text = path.read_text(encoding="utf-8")
        meta, _, body = split(text)
        if "strongest_form" in meta:
            continue
        spec = CLAIMS[meta["id"]]
        english = (ROOT / "claims" / f"{meta['id']}.md").read_text(encoding="utf-8")
        out = {
            "id": meta["id"],
            "source": fingerprint(english),
            "title": meta["title"],
            "claim": meta["claim"],
            "strongest_form": spec["fr_strongest"],
            "weaker_forms": spec["fr_weaker"],
            "scope": meta["scope"],
            "method": meta["method"],
            "assumptions": meta["assumptions"],
            "subclaims": [
                {"id": sub["id"], "statement": spec["fr_subclaims"][sub["id"]]}
                for sub in spec.get("subclaims", [])
            ],
        }
        path.write_text("<!--\n+++\n" + dump(out, FR_ORDER) + "\n+++\n-->\n\n" + body + "\n", encoding="utf-8")
        migrated += 1

    print(f"{migrated} sheet(s) migrated to schema 2")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
