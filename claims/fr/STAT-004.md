<!--
+++
id = "STAT-004"
source = "c566658674d0"
title = "Environ 20 % des spots génèrent environ 80 % de l'espérance de gain"
claim = "Environ 20 % des situations de décision (spots) génèrent environ 80 % de l'espérance de gain d'un joueur."
strongest_form = "Environ 20 % des spots génèrent environ 80 % de l'espérance de gain d'un joueur, quel que soit le joueur, la taxonomie et la politique de référence."
weaker_forms = [
  "La concentration est une grandeur à mesurer, qui dépend du joueur, de la taxonomie et de la politique de référence ; le seul bruit d'estimation gonfle la part apparente des 20 % du haut.",
]
scope = "Cash games NLHE, par limite, format et population ; les décisions d'un joueur (ou d'une population) regroupées dans une taxonomie de spots qui s'excluent mutuellement."
method = "Courbe de concentration préenregistrée des contributions d'EV par spot, parties positive et négative séparées, avec un intervalle bootstrap par grappes pour la part des 20 % du haut, comparé à une bande préenregistrée ; sensibilité à la granularité et aux limites ; validation sur un échantillon disjoint. Vérifié d'abord sur des cas synthétiques égal, concentré, signé et à total nul."
assumptions = [
  "Les spots forment une taxonomie où ils s'excluent mutuellement, avec une unité d'observation fixe (une décision) ; aucune décision et aucune EV n'est comptée dans deux spots ou sur deux streets.",
  "L'EV mesurée est la contribution nette espérée de chaque décision selon une politique ou un modèle déclaré, par rapport à une référence explicite, en bb/100. Ce n'est ni le profit réalisé ni la perte d'EV évitable (STAT-005).",
  "Contribution par spot = fréquence d'apparition x contribution espérée conditionnelle, avec le même dénominateur (pour 100 mains) pour chaque spot.",
  "Les contributions sont signées. Les parties positive et négative sont présentées séparément, chacune avec son propre dénominateur ; une part d'un total net signé n'est pas utilisée.",
  "Ce qui compte comme « environ 80 % » est une bande fixée avant de voir les données (l'exemple utilise 70-90 %, à titre d'illustration).",
  "L'incertitude est estimée en rééchantillonnant l'unité indépendante (main, session ou joueur), pas les décisions individuelles.",
  "Les cas synthétiques sont des illustrations, pas des mesures sur de vrais joueurs.",
]
+++
-->
<!-- BEGIN GENERATED HEADER: edit the front matter above, then run `python -m poker_claims_lab render` -->
<div align="center">

# STAT-004 · Environ 20 % des spots génèrent environ 80 % de l'espérance de gain

<img alt="verdict: Non évalué" src="https://img.shields.io/badge/verdict-Non_%C3%A9valu%C3%A9-8c959f?style=for-the-badge"> <img alt="relecture: non relue" src="https://img.shields.io/badge/relecture-non_relue-8c959f?style=for-the-badge">

[← toutes les fiches](README.md) · [comment les verdicts sont établis (en anglais)](../../docs/PROTOCOL.md) · [📘 glossaire](../../docs/GLOSSAIRE.md) · [🇬🇧 English version](../STAT-004.md)

</div>

> 💬 **Affirmation testée**
>
> *Environ 20 % des situations de décision (spots) génèrent environ 80 % de l'espérance de gain d'un joueur.*

**Verdict :** ⚪ **Non évalué**. Pas encore évalué : les outils, les données ou la relecture manquent encore. **Relecture :** non relue, pas encore vérifiée par un second contributeur.

**Type de preuve:** — · **Maturité:** exploratoire · **Validité du modèle:** simulé · **Validité externe:** non testée sur données réelles

| 🗂️ **En bref** | |
| :-- | :-- |
| 🎯 **Champ** | Cash games NLHE, par limite, format et population ; les décisions d'un joueur (ou d'une population) regroupées dans une taxonomie de spots qui s'excluent mutuellement. |
| 🔢 **Quantificateur** | de prévalence — Une part, une fréquence ou une proportion dans une population (« environ 80 % »). |
| 💪 **Forme raisonnable la plus forte** | Environ 20 % des spots génèrent environ 80 % de l'espérance de gain d'un joueur, quel que soit le joueur, la taxonomie et la politique de référence. |
| 🪶 **Formes plus faibles qui survivent** | — La concentration est une grandeur à mesurer, qui dépend du joueur, de la taxonomie et de la politique de référence ; le seul bruit d'estimation gonfle la part apparente des 20 % du haut. |
| 🧪 **Méthode** | Courbe de concentration préenregistrée des contributions d'EV par spot, parties positive et négative séparées, avec un intervalle bootstrap par grappes pour la part des 20 % du haut, comparé à une bande préenregistrée ; sensibilité à la granularité et aux limites ; validation sur un échantillon disjoint. Vérifié d'abord sur des cas synthétiques égal, concentré, signé et à total nul. |
| 📂 **Preuves** | [`examples/stat004_spot_ev_concentration.py`](../../examples/stat004_spot_ev_concentration.py) · [`tests/test_spots.py`](../../tests/test_spots.py) |
| 📚 **Références** | — |

<details>
<summary>📌 <b>Hypothèses dont dépend le verdict</b> (7)</summary>

1. Les spots forment une taxonomie où ils s'excluent mutuellement, avec une unité d'observation fixe (une décision) ; aucune décision et aucune EV n'est comptée dans deux spots ou sur deux streets.
2. L'EV mesurée est la contribution nette espérée de chaque décision selon une politique ou un modèle déclaré, par rapport à une référence explicite, en bb/100. Ce n'est ni le profit réalisé ni la perte d'EV évitable (STAT-005).
3. Contribution par spot = fréquence d'apparition x contribution espérée conditionnelle, avec le même dénominateur (pour 100 mains) pour chaque spot.
4. Les contributions sont signées. Les parties positive et négative sont présentées séparément, chacune avec son propre dénominateur ; une part d'un total net signé n'est pas utilisée.
5. Ce qui compte comme « environ 80 % » est une bande fixée avant de voir les données (l'exemple utilise 70-90 %, à titre d'illustration).
6. L'incertitude est estimée en rééchantillonnant l'unité indépendante (main, session ou joueur), pas les décisions individuelles.
7. Les cas synthétiques sont des illustrations, pas des mesures sur de vrais joueurs.

</details>

<!-- END GENERATED HEADER -->

## 💡 En une minute

> [!TIP]
> L'hypothèse : *environ 20 % des situations de décision génèrent environ
> 80 % de l'[espérance de gain](../../docs/GLOSSAIRE.md#expected-value)*. C'est une question de recherche, pas un
> fait mesuré : aucun ratio [80/20](../../docs/GLOSSAIRE.md#pareto) n'est supposé. La mesurer pose deux
> pièges. Les contributions d'EV peuvent être **négatives**, donc une
> « part du total » peut dépasser 100 % ou ne pas être définie. Et une part
> mesurée sur un [échantillon](../../docs/GLOSSAIRE.md#sample) demande un **intervalle** : sur des données
> synthétiques, une vraie part de 64 % ressort à 62 % avec un intervalle
> de 53 à 73 %, ce qui ne confirme ni ne réfute « environ 80 % ». La fiche
> reste **ouverte** tant que des données réelles n'ont pas été analysées.

## 📖 Les mots à connaître

| mot | sens, en termes simples |
| --- | --- |
| **spot** | un type de décision (« open au bouton, 100 bb de profondeur », « big blind face à une overbet à la river »...) |
| **contribution d'EV** $c_i$ | l'espérance de gain qu'ajoutent les décisions du joueur dans le spot $i$, pour 100 mains, par rapport à une référence déclarée. Elle peut être **négative** |
| **partie positive / négative** | la somme des contributions positives, et la somme des pertes (en nombres positifs), chacune présentée à part |
| **part des 20 % du haut** | la partie d'un total portée par le meilleur cinquième des spots |
| **session** | un bloc de jeu ; les décisions d'une même session sont [corrélées](../../docs/GLOSSAIRE.md#correlation) (mêmes adversaires, même humeur) |
| **[bootstrap](../../docs/GLOSSAIRE.md#bootstrap) par grappes** | estimer l'incertitude en rééchantillonnant des sessions entières, avec remise, de nombreuses fois |
| **bande [préenregistrée](../../docs/GLOSSAIRE.md#pre-registration)** | l'intervalle qui compte comme « environ 80 % », fixé avant de voir les données, ici 70 à 90 % |

Ce n'est pas la même question que [STAT-001](STAT-001.md) (les profits
entre **joueurs**) ou [STAT-005](STAT-005.md) (la **perte** évitable entre
spots et ce qu'il faut étudier).

## 🧮 Les maths

On sépare les contributions en parties positive et négative :

```math
P = \sum_i \max(c_i, 0), \qquad
N = \sum_i \max(-c_i, 0), \qquad
\text{net} = P - N .
```

La part des 20 % du haut est calculée **dans chaque partie**, avec son
propre dénominateur :

```math
\text{part}^{+}_{20\%} = \frac{\text{somme du plus grand cinquième des } c_i \text{ positifs}}{P},
\qquad
\text{part}^{-}_{20\%} = \frac{\text{somme du plus grand cinquième des pertes}}{N}.
```

Les deux sont entre 0 et 1. Une part du **net**, somme du cinquième du
haut ÷ $(P - N)$, ne l'est pas : quand les pertes font baisser le net,
elle peut dépasser 1, et quand $P = N$, c'est une division par zéro.

**Verdict par rapport à la bande.** Avec un intervalle à 90 % $[a, b]$ pour
la part et la bande préenregistrée $[0.70, 0.90]$ :

```math
[a, b] \subseteq [0.70, 0.90] \Rightarrow \text{compatible avec 80/20},
\qquad
[a, b] \cap [0.70, 0.90] = \varnothing \Rightarrow \text{pas 80/20},
\qquad
\text{sinon non concluant}.
```

<details>
<summary>🔎 Pourquoi rééchantillonner des sessions, pas des décisions</summary>

Si les décisions d'une session partagent un décalage aléatoire $u_s$,
leurs résultats sont positivement corrélés. La [variance](../../docs/GLOSSAIRE.md#variance) du total d'une
session est alors plus grande que la somme des variances de ses décisions
(elle ajoute les termes de covariance). Rééchantillonner les décisions
une par une les traite comme [indépendantes](../../docs/GLOSSAIRE.md#independence) et ignore ces termes, donc
l'intervalle sort trop étroit. Rééchantillonner des sessions entières
garde la corrélation interne de chaque session, et la distribution
bootstrap de la part reflète alors la vraie variabilité d'échantillonnage.
Sur les données synthétiques ci-dessous, ces intervalles à 90 % ont
contenu la vraie valeur pour 95 % de 40 graines. $\blacksquare$

</details>

## 📊 Les résultats

**La chaîne de traitement :**

```mermaid
flowchart LR
    D["décisions<br/>(une par ligne)"] --> T["taxonomie des spots<br/>chaque décision → exactement un spot"]
    T --> C["contribution par spot<br/>fréquence × EV par occurrence (bb/100)"]
    C --> P["partie positive<br/>son propre total"]
    C --> N["partie négative<br/>son propre total"]
    P --> S["part des 20 % du haut<br/>avec un intervalle bootstrap par grappes"]
    N --> S2["part des 20 % du haut<br/>des pertes"]
    S --> B{"dans la bande<br/>préenregistrée ?"}
    classDef good fill:#dafbe1,stroke:#1a7f37,color:#0d1117
    classDef bad fill:#ffebe9,stroke:#cf222e,color:#0d1117
    classDef info fill:#ddf4ff,stroke:#0969da,color:#0d1117
    class P,S good
    class N,S2 bad
    class D,T,C info
```

**Pourquoi une EV signée demande de la prudence.** Quatre cas synthétiques
de 10 spots ([bb/100](../../docs/GLOSSAIRE.md#winrate)) :

| cas | contributions | net | partie positive : 20 % du haut | partie négative : 20 % du haut | part du **net** (non utilisée) |
| --- | --- | ---: | ---: | ---: | ---: |
| A égal | 1 × 10 | +10 | 20 % | aucune | 20 % |
| B concentré | 40, 40, 2.5 × 8 | +100 | 80 % | aucune | 80 % |
| C signé | 5, 3, 2, 0 × 5, −1, −4 | +5 | 80 % | 100 % | ❌ $\color{#cf222e}{\textsf{160}}$ % |
| D net nul | 3, 2, 0 × 6, −2, −3 | 0 | 100 % | 100 % | ❌ $\color{#cf222e}{\textsf{non définie}}$ |

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#0969da"}}}}%%
xychart-beta
    title "Cas C : contribution de chaque spot (bb/100)"
    x-axis ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9", "S10"]
    y-axis "bb/100" -5 --> 6
    bar [5, 3, 2, 0, 0, 0, 0, 0, -1, -4]
```

Dans le cas C, les deux meilleurs spots « portent 160 % de l'EV » parce
que les spots négatifs font baisser le total net. Présenter les deux
parties séparément donne des nombres qui ont un sens dans tous les cas.

**Une répétition générale synthétique.** 1 000 sessions de 20 décisions,
10 spots, chaque session avec son propre décalage aléatoire. Vraie part des
20 % du haut : 64 %.

| mesure | part des 20 % du haut | intervalle à 90 % | par rapport à la bande 70-90 % |
| --- | ---: | --- | --- |
| toutes les sessions, 10 spots | 62 % | 53 %–73 % | ⚠️ $\color{#bf8700}{\textsf{non concluant}}$ (chevauche) |
| mêmes décisions, 5 spots plus grossiers (vraie valeur 41 %) | 42 % | 36 %–50 % | ❌ sous la bande |
| moitié développement des sessions | 60 % | 50 %–75 % | ⚠️ chevauche |
| moitié test des sessions | 62 % | 51 %–76 % | ⚠️ chevauche |

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#0969da, #bf8700, #bf8700"}}}}%%
xychart-beta
    title "Part estimée (bleu) et bornes de l'intervalle à 90 % (orange), %"
    x-axis ["10 spots", "5 spots", "développement", "test"]
    y-axis "part des 20 % du haut (%)" 0 --> 100
    bar [62, 42, 60, 62]
    line [53, 36, 50, 51]
    line [73, 50, 75, 76]
```

* **L'intervalle compte.** 53 à 73 % chevauche la bande 70 à 90 % : le
  verdict est *non concluant*, ni « 80/20 confirmé » ni « réfuté ».
* **La granularité compte.** Les mêmes décisions regroupées en 5 spots au
  lieu de 10 donnent 42 % au lieu de 62 %. La taxonomie doit être fixée à
  l'avance.
* **L'unité indépendante est la session**, et un découpage disjoint
  (développement / test) vérifie que le résultat n'est pas un accident
  d'un seul échantillon.

**Protocole pour des données réelles :**

1. Préenregistrer ([modèle](../../docs/PREREGISTRATION_TEMPLATE.md), en
   anglais) la taxonomie des spots, l'estimateur d'EV et sa référence,
   l'unité (bb/100), la bande qui compte comme « environ 80 % », l'unité
   indépendante et le découpage.
2. Commencer par des historiques de mains de cash game NLHE hors ligne,
   par limite, format et population (import FPDB-3, feuille de route), en
   documentant le rake, l'échantillonnage et la sélection.
3. Pour chaque spot, estimer la fréquence d'apparition et la contribution
   espérée conditionnelle, puis la contribution en bb/100.
4. Présenter le total net, les deux parties, leurs courbes de
   concentration et la part des 20 % du haut avec un intervalle bootstrap
   par grappes.
5. Vérifier la sensibilité à la granularité et aux limites, et valider
   sur l'[échantillon de test](../../docs/GLOSSAIRE.md#hold-out). Aucun seuil n'est réglé après avoir vu les
   résultats.

### Totaux indéfinis et intervalles conditionnels

Une strate dont la contribution totale n'est pas positive compte pour 0 dans la
partie positive. Quand aucune strate n'a de contribution positive, la
concentration est **indéfinie** — ni 0 % ni 100 % — et aucune part n'est
rapportée ; il en va de même pour une strate unique. L'intervalle bootstrap
n'utilise que les rééchantillonnages dont le total est positif, rapporte la
fraction exclue, et n'est pas donné quand moins de 90 % des rééchantillonnages
sont définis (un seuil fixé à l'avance) : tout intervalle est donc conditionnel
au fait que le rééchantillonnage contienne une masse positive. Classer les
strates par impact estimé exagère aussi la concentration, car le bruit le plus
grand est sélectionné en haut ; les strates rares sont donc regroupées selon un
seuil préenregistré avant le classement.

## ⚖️ Verdict

> [!NOTE]
> **Ouvert.** La méthode est définie et implémentée
> (`poker_claims_lab.spots` : `signed_report`,
> `cluster_bootstrap_top_share`, `band_verdict`) et vérifiée sur des cas
> synthétiques égal, concentré, signé et à total nul. Aucune donnée réelle
> n'a été analysée. La concentration par spot, quelle qu'elle soit, ne dit
> rien à elle seule du talent d'un joueur ni de ce qu'il faut étudier
> (voir [STAT-005](STAT-005.md)).

## ❓ Questions ouvertes

* Le résultat sur des historiques de mains autorisés et anonymisés, avec
  un estimateur d'EV défendable.
* À quel point la réponse dépend de la politique de référence.
* Si la part est stable d'une limite, d'un format et d'une année à
  l'autre.

## 🔁 Reproduire

```bash
python examples/stat004_spot_ev_concentration.py
python -m pytest tests/test_spots.py
```
