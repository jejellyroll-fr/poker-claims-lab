<!--
+++
id = "HEUR-001"
source = "91d48df16d74"
title = "Les heuristiques se généralisent d'un spot à l'autre"
claim = "Une heuristique qui fonctionne dans les spots pour lesquels elle a été conçue (par exemple « c-bet petit sur les boards secs ») fonctionne à peu près aussi bien dans d'autres spots."
strongest_form = "Une heuristique de poker qui marche sur les spots pour lesquels elle a été conçue se généralise à des spots inédits, à l'intérieur d'une marge économique préenregistrée."
weaker_forms = []
scope = "Heuristiques postflop en NLHE, jugées par la perte d'EV par décision par rapport à une politique de référence déclarée."
method = "Test de non-infériorité préenregistré de la dégradation (perte sur l'échantillon de test moins perte sur l'échantillon de développement) par rapport à une marge delta, plus un plafond de perte absolue ; résultats classés en étayé dans la marge / échoue / non concluant. Illustré sur des pertes synthétiques avec graine ; à lancer sur des spots résolus."
assumptions = [
  "Une heuristique est une règle qui associe des caractéristiques observables (board, position, tapis) à une action ou une fréquence.",
  "Sa qualité est sa perte d'EV par décision par rapport à une politique de référence préenregistrée (une approximation d'équilibre ou une référence exploitante), en bb par décision.",
  "« Fonctionne à peu près aussi bien » signifie : la perte sur l'échantillon de test dépasse celle de développement de moins d'une marge delta préenregistrée, ET la perte sur l'échantillon de test reste sous un plafond absolu préenregistré.",
  "Les spots de développement et de test sont disjoints et séparés selon une variable que l'heuristique n'utilise pas ; rien de l'échantillon de test ne sert à concevoir l'heuristique.",
  "Les bornes de confiance utilisent l'approximation normale, au niveau de l'unité indépendante (décision, main ou grappe de boards), avec une correction de Bonferroni quand plusieurs heuristiques ou sous-groupes sont testés.",
]
+++
-->
<!-- BEGIN GENERATED HEADER: edit the front matter above, then run `python -m poker_claims_lab render` -->
<div align="center">

# HEUR-001 · Les heuristiques se généralisent d'un spot à l'autre

<img alt="verdict: Non évalué" src="https://img.shields.io/badge/verdict-Non_%C3%A9valu%C3%A9-8c959f?style=for-the-badge"> <img alt="relecture: non relue" src="https://img.shields.io/badge/relecture-non_relue-8c959f?style=for-the-badge">

[← toutes les fiches](README.md) · [comment les verdicts sont établis (en anglais)](../../docs/PROTOCOL.md) · [📘 glossaire](../../docs/GLOSSAIRE.md) · [🇬🇧 English version](../HEUR-001.md)

</div>

> 💬 **Affirmation testée**
>
> *Une heuristique qui fonctionne dans les spots pour lesquels elle a été conçue (par exemple « c-bet petit sur les boards secs ») fonctionne à peu près aussi bien dans d'autres spots.*

**Verdict :** ⚪ **Non évalué**. Pas encore évalué : les outils, les données ou la relecture manquent encore. **Relecture :** non relue, pas encore vérifiée par un second contributeur.

**Type de preuve:** — · **Maturité:** exploratoire · **Validité du modèle:** approché · **Validité externe:** non testée sur données réelles

| 🗂️ **En bref** | |
| :-- | :-- |
| 🎯 **Champ** | Heuristiques postflop en NLHE, jugées par la perte d'EV par décision par rapport à une politique de référence déclarée. |
| 🔢 **Quantificateur** | méthodologique — Une affirmation sur la façon d'étudier ou de mesurer, pas sur le jeu. |
| 💪 **Forme raisonnable la plus forte** | Une heuristique de poker qui marche sur les spots pour lesquels elle a été conçue se généralise à des spots inédits, à l'intérieur d'une marge économique préenregistrée. |
| 🪶 **Formes plus faibles qui survivent** | — |
| 🧪 **Méthode** | Test de non-infériorité préenregistré de la dégradation (perte sur l'échantillon de test moins perte sur l'échantillon de développement) par rapport à une marge delta, plus un plafond de perte absolue ; résultats classés en étayé dans la marge / échoue / non concluant. Illustré sur des pertes synthétiques avec graine ; à lancer sur des spots résolus. |
| 📂 **Preuves** | [`examples/heur001_noninferiority.py`](../../examples/heur001_noninferiority.py) · [`tests/test_noninferiority.py`](../../tests/test_noninferiority.py) |
| 📚 **Références** | — |

<details>
<summary>📌 <b>Hypothèses dont dépend le verdict</b> (5)</summary>

1. Une heuristique est une règle qui associe des caractéristiques observables (board, position, tapis) à une action ou une fréquence.
2. Sa qualité est sa perte d'EV par décision par rapport à une politique de référence préenregistrée (une approximation d'équilibre ou une référence exploitante), en bb par décision.
3. « Fonctionne à peu près aussi bien » signifie : la perte sur l'échantillon de test dépasse celle de développement de moins d'une marge delta préenregistrée, ET la perte sur l'échantillon de test reste sous un plafond absolu préenregistré.
4. Les spots de développement et de test sont disjoints et séparés selon une variable que l'heuristique n'utilise pas ; rien de l'échantillon de test ne sert à concevoir l'heuristique.
5. Les bornes de confiance utilisent l'approximation normale, au niveau de l'unité indépendante (décision, main ou grappe de boards), avec une correction de Bonferroni quand plusieurs heuristiques ou sous-groupes sont testés.

</details>

<!-- END GENERATED HEADER -->

## 💡 En une minute

> [!TIP]
> L'hypothèse : *une règle simple qui marche sur les spots utilisés pour la
> concevoir marche à peu près aussi bien sur de nouveaux spots*. Par
> exemple « sur les boards secs, c-bet petit à haute fréquence », conçue à
> partir d'un [échantillon](../../docs/GLOSSAIRE.md#sample) de spots résolus puis appliquée partout. La
> tester correctement demande plus que « la différence n'est pas
> significative », ce qu'une petite étude trouve presque toujours. Cette
> fiche définit le test (un test de [**non-infériorité**](../../docs/GLOSSAIRE.md#non-inferiority) avec une marge
> fixée à l'avance), montre sur des données synthétiques à quoi ressemble
> chaque issue, et reste **ouverte** tant qu'aucune vraie règle n'a été
> testée.

## 📖 Les mots à connaître

| mot | sens, en termes simples |
| --- | --- |
| **heuristique** | une règle simple qui remplace une solution complète |
| **perte d'[EV](../../docs/GLOSSAIRE.md#expected-value)** | combien de big blinds par décision la règle abandonne par rapport à une stratégie de référence |
| **échantillon de développement** | les spots qui servent à construire la règle |
| [**échantillon de test**](../../docs/GLOSSAIRE.md#hold-out) | des spots séparés que la règle n'a jamais vus, utilisés une seule fois, pour le test |
| **dégradation** $D$ | de combien la règle perd plus sur l'échantillon de test que sur celui de développement |
| **marge** $\delta$ | la plus grande dégradation sans importance en pratique, fixée **avant** de regarder les données |
| **plafond** | la plus grande perte acceptable sur de nouveaux spots, elle aussi fixée à l'avance |
| [**borne de confiance**](../../docs/GLOSSAIRE.md#confidence-interval) | la plus haute (ou plus basse) valeur de $D$ encore compatible avec les données, à un niveau de confiance choisi |
| **grappe** (cluster) | un groupe de décisions qui ne sont pas [indépendantes](../../docs/GLOSSAIRE.md#independence) (même board, même main) |
| [**puissance**](../../docs/GLOSSAIRE.md#power) | la [probabilité](../../docs/GLOSSAIRE.md#probability) qu'une étude conclue *étayé* quand la règle se généralise vraiment |

## 🧮 Les maths

Pertes moyennes $\bar L_{\text{dev}}$ et $\bar L_{\text{test}}$, avec
[erreurs types](../../docs/GLOSSAIRE.md#standard-error) $SE_{\text{dev}}$ et $SE_{\text{test}}$ (calculées par
grappe quand des décisions partagent un board ou une main) :

```math
\hat D = \bar L_{\text{test}} - \bar L_{\text{dev}},
\qquad
\text{SE}(\hat D) = \sqrt{SE_{\text{dev}}^2 + SE_{\text{test}}^2},
\qquad
U = \hat D + z_{1-\alpha}\,\text{SE}(\hat D).
```

$U$ est la borne de confiance supérieure unilatérale : avec $\alpha = 0.05$,
$z_{0.95} \approx 1.645$. La règle de décision :

```math
\text{étayé dans la marge} \iff
U \lt \delta
\;\text{ et }\;
\bar L_{\text{test}} + z_{1-\alpha}\,SE_{\text{test}} \lt \text{plafond}.
```

Si la borne **inférieure** de $D$ est au-dessus de $\delta$, ou celle de la
perte de test au-dessus du plafond, la règle **échoue** ; tout autre cas
est **non concluant**. Avec $k$ règles ou sous-groupes testés, on utilise
$\alpha / k$ ([Bonferroni](../../docs/GLOSSAIRE.md#multiple-comparisons)).

**Puissance** avec $n$ décisions indépendantes par échantillon, une
dispersion $s$ et une vraie dégradation $D$ :

```math
\text{puissance} = \Phi\!\left(\frac{\delta - D}{s\sqrt{2/n}} - z_{1-\alpha}\right).
```

<details>
<summary>🔎 Pourquoi « pas significativement pire » est le mauvais test</summary>

L'ancien critère disait que la règle se généralise quand la borne
inférieure $\hat D - z_{1-\alpha}\text{SE}$ vaut au plus 0, c'est-à-dire
quand les données ne permettent pas de montrer une dégradation. Son
résultat dépend de $\text{SE}$, donc de la taille de l'échantillon, plus
que de $D$ :

* quand $n$ est petit, $\text{SE}$ est grand, la borne inférieure est
  sous 0 pour presque n'importe quel $D$ : tout « se généralise » ;
* quand $n$ est grand, $\text{SE} \to 0$, et n'importe quel $D \gt 0$,
  même minuscule, rend la borne inférieure positive : tout « échoue ».

La règle de non-infériorité demande plutôt si $D$ est démontré **sous une
marge qui compte**. Un intervalle large ne peut pas passer ; un intervalle
précis avec un $D$ négligeable le peut.

**Formule de puissance.** Avec le même $n$ et la même dispersion $s$ par
échantillon, $\text{SE}(\hat D) = s\sqrt{2/n}$. $\hat D$ suit à peu près
une [loi normale](../../docs/GLOSSAIRE.md#normal-distribution) de moyenne $D$, donc
$\Pr[U \lt \delta] = \Pr\bigl[\hat D \lt \delta - z_{1-\alpha}\text{SE}\bigr]
= \Phi\bigl((\delta - D)/\text{SE} - z_{1-\alpha}\bigr)$. $\blacksquare$

</details>

**Quel plan, et comment la borne est calculée.** Choisir le plan avant de voir
les données : *indépendant* (une décision sans lien par unité), *en grappes*
(les décisions partageant un board, une main, une session ou un joueur sont
sommées par grappe, et c'est le nombre de grappes, pas de décisions, qui
détermine la borne) ou *apparié* (chaque décision de test est associée à sa
contrepartie de développement ; on analyse la différence par paire, jamais les
deux erreurs types marginales). Avec $G$ grappes, la borne utilise une valeur
critique de Student à $G - 1$ degrés de liberté, et $G$ est rapporté. En dessous
de 10 grappes ou 30 décisions, le résultat est *non concluant* sauf si un
plancher plus bas a été préenregistré. Les comparaisons multiples divisent
$\alpha$ (Bonferroni), et le calcul de puissance est gonflé par l'effet de plan
$1 + (m - 1)\rho$ pour des grappes de $m$ décisions de [corrélation](../../docs/GLOSSAIRE.md#correlation) intra-grappe
$\rho$. Les grappes multiples (board et joueur) ne sont pas implémentées :
utiliser le facteur unique le plus grossier et le dire.

## 📊 Les résultats

**Le protocole** (liste complète dans
[docs/PREREGISTRATION_TEMPLATE.md](../../docs/PREREGISTRATION_TEMPLATE.md),
en anglais) :

```mermaid
flowchart TD
    P["1. Préenregistrer<br/>heuristique, caractéristiques, référence, mesure,<br/>marge δ, plafond, α, découpage, grappes"] --> S["2. Séparer les spots selon une variable<br/>que l'heuristique n'utilise pas"]
    S --> D["3. Échantillon de développement<br/>concevoir / régler la règle"]
    S --> H["4. Échantillon de test<br/>utilisé une fois, pour le test"]
    D --> L["5. Perte d'EV moyenne par décision<br/>sur chaque échantillon, avec erreurs types"]
    H --> L
    L --> T{"6. Borne supérieure de la<br/>dégradation sous δ ?"}
    T -- "oui" --> C{"7. Borne supérieure de la<br/>perte de test sous le plafond ?"}
    T -- "borne inférieure au-dessus de δ" --> F["❌ échoue"]
    T -- "l'intervalle touche δ" --> I["⚠️ non concluant"]
    C -- oui --> OK["✅ étayé dans la marge"]
    C -- "borne inférieure au-dessus du plafond" --> F
    C -- "l'intervalle touche le plafond" --> I
    classDef good fill:#dafbe1,stroke:#1a7f37,color:#0d1117
    classDef bad fill:#ffebe9,stroke:#cf222e,color:#0d1117
    classDef warn fill:#fff8c5,stroke:#bf8700,color:#0d1117
    class OK good
    class F bad
    class I warn
```

**Exemple jouet.** Pertes synthétiques avec graine
(`examples/heur001_noninferiority.py`), dispersion 0.25 bb par décision,
marge $\delta = 0.05$, plafond 0.30, $\alpha = 0.05$ unilatéral :

| scénario | décisions par échantillon | dégradation [IC 90 %] | perte de test | verdict | ancien critère |
| --- | ---: | --- | ---: | --- | --- |
| 1 bonne puissance, petite dégradation | 4 000 | +0.012 [+0.003, +0.021] | 0.112 | ✅ $\color{#1a7f37}{\textsf{étayé dans la marge}}$ | ❌ ne se généralise pas |
| 2 puissance insuffisante | 30 | +0.091 [−0.027, +0.209] | 0.197 | ⚠️ $\color{#bf8700}{\textsf{non concluant}}$ | ✅ se généralise |
| 3 nettement pire sur les nouveaux spots | 4 000 | +0.153 [+0.144, +0.162] | 0.251 | ❌ $\color{#cf222e}{\textsf{échoue (au-dessus de la marge)}}$ | ❌ ne se généralise pas |
| 4 aussi mauvaise sur les deux échantillons | 4 000 | −0.000 [−0.009, +0.009] | 0.598 | ❌ $\color{#cf222e}{\textsf{échoue (au-dessus du plafond)}}$ | ✅ se généralise |
| 5a 40 boards, boards ignorés | 4 000 | +0.001 [−0.011, +0.013] | 0.152 | ✅ étayé dans la marge | ✅ se généralise |
| 5b 40 boards, grappes par board | 4 000 | +0.001 [−0.082, +0.083] | 0.152 | ⚠️ $\color{#bf8700}{\textsf{non concluant}}$ | ✅ se généralise |

Les mêmes intervalles à 90 %, tracés face à la marge (• est l'estimation) :

```text
                    -0.10               0      δ=0.05     0.10      0.15      0.20      0.25
                    |                   |         |         |         |         |         |
1 étayé             |                   |[•=]     |         |         |         |         |
2 non concluant     |              [======================•======================]        |
3 échoue (> δ)      |                   |         |         |        [=•]       |         |
5a boards ignorés   |                 [=•==]      |         |         |         |         |
5b grappes boards   |   [===============•===============]   |         |         |         |
```

* Le scénario 2 est le piège de l'ancien critère : l'intervalle est
  compatible avec aucune dégradation **et** avec une dégradation quatre
  fois plus grande que la marge.
* Le scénario 4 montre pourquoi il faut un plafond : aucune dégradation,
  mais une mauvaise règle.
* Les scénarios 5a et 5b utilisent les **mêmes données**. 4 000 décisions
  viennent de seulement 40 boards, et les décisions sur le même board
  partagent un effet de board. Les traiter comme indépendantes rend
  l'intervalle environ 7 fois trop étroit et donne à tort *étayé*.

**Combien de décisions ?** Puissance avec une dispersion de 0.25 et aucune
vraie dégradation (décisions indépendantes) :

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#0969da"}}}}%%
xychart-beta
    title "Probabilité de conclure « étayé » quand la règle se généralise vraiment"
    x-axis "décisions par échantillon" ["30", "100", "310", "1000"]
    y-axis "puissance (%)" 0 --> 100
    bar [19, 41, 80, 100]
```

## ⚖️ Verdict

> [!NOTE]
> **Ouvert.** Le protocole est défini et implémenté
> (`poker_claims_lab.noninferiority`), et l'exemple jouet montre chaque
> issue. Aucune vraie heuristique n'a encore été testée : il faut des spots
> résolus comme référence (solveur [CFR](../../docs/GLOSSAIRE.md#regret) de poker-eval), une étude
> [préenregistrée](../../docs/GLOSSAIRE.md#pre-registration) et un échantillon de test.

## ❓ Questions ouvertes

* Quelle référence : un [équilibre](../../docs/GLOSSAIRE.md#nash-equilibrium) de solveur (l'heuristique est-elle une
  bonne *approximation* ?) ou une [meilleure réponse](../../docs/GLOSSAIRE.md#best-response) à une population
  (est-elle *rentable* ?) ? Les deux peuvent diverger (voir
  [GTO-001](GTO-001.md), [GTO-002](GTO-002.md)).
* Quelle marge a un sens économique pour un format et une limite donnés ?
* Les plans appariés : évaluer l'heuristique et la référence sur les mêmes
  spots retire de la perte elle-même le bruit d'un spot à l'autre.

## 🔁 Reproduire

```bash
python examples/heur001_noninferiority.py
python -m pytest tests/test_noninferiority.py
```
