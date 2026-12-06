<!--
+++
id = "STAT-005"
source = "5da09da6f408"
title = "Les spots les plus fréquents portent l'essentiel de l'EV récupérable et doivent être étudiés en premier"
claim = "Environ 20 % des spots représentent environ 80 % de la perte d'EV récupérable d'un joueur, et les spots les plus fréquents doivent être étudiés en premier."
strongest_form = "Environ 20 % des spots représentent environ 80 % de la perte d'EV récupérable d'un joueur, et les spots les plus fréquents doivent donc être étudiés en premier."
weaker_forms = [
  "L'impact vaut fréquence fois perte par occurrence ; la priorité d'étude dépend aussi de la part récupérable et du temps d'étude, et la fréquence seule ne classe pas l'impact.",
]
scope = "Cash games NLHE ; les décisions d'un joueur regroupées dans une taxonomie de spots qui s'excluent mutuellement ; perte d'EV par rapport à une politique de référence déclarée."
method = "Arithmétique exacte sur un contre-exemple à deux spots (fréquence contre rang d'impact), un score de priorité sous des hypothèses d'apprentissage déclarées, des courbes de concentration sur des strates synthétiques, et une simulation avec graine de la façon dont le bruit d'estimation gonfle la concentration. Partie empirique : étude préenregistrée prévue sur des historiques de mains."
assumptions = [
  "Les spots forment une taxonomie où ils s'excluent mutuellement (position, street, type de pot, profondeur de tapis, historique d'actions) ; chaque décision appartient à exactement un spot.",
  "La perte d'EV par décision est mesurée par rapport à une politique de référence déclarée (une approximation d'équilibre ou un modèle d'adversaire), comme un regret local avec le reste de la stratégie fixé ; les gains en amont et en aval ne sont pas additionnés.",
  "Impact = fréquence pour 100 mains x perte moyenne par occurrence, en bb/100.",
  "La part récupérable et les heures d'étude sont des hypothèses sur l'apprentissage, pas des mesures ; elles sont présentées séparément de l'estimation d'EV.",
  "Le contre-exemple et les strates jouets sont des nombres synthétiques choisis pour l'illustration.",
]

[[subclaims]]
id = "STAT-005-a"
statement = "Environ 20 % des spots représentent environ 80 % de la perte d'EV récupérable."

[[subclaims]]
id = "STAT-005-b"
statement = "Les spots les plus fréquents doivent être étudiés en premier."
+++
-->
<!-- BEGIN GENERATED HEADER: edit the front matter above, then run `python -m poker_claims_lab render` -->
<div align="center">

# STAT-005 · Les spots les plus fréquents portent l'essentiel de l'EV récupérable et doivent être étudiés en premier

<img alt="verdict: Non évalué" src="https://img.shields.io/badge/verdict-Non_%C3%A9valu%C3%A9-8c959f?style=for-the-badge"> <img alt="relecture: non relue" src="https://img.shields.io/badge/relecture-non_relue-8c959f?style=for-the-badge">

[← toutes les fiches](README.md) · [comment les verdicts sont établis (en anglais)](../../docs/PROTOCOL.md) · [📘 glossaire](../../docs/GLOSSAIRE.md) · [🇬🇧 English version](../STAT-005.md)

</div>

> 💬 **Affirmation testée**
>
> *Environ 20 % des spots représentent environ 80 % de la perte d'EV récupérable d'un joueur, et les spots les plus fréquents doivent être étudiés en premier.*

**Verdict :** ⚪ **Non évalué**. Pas encore évalué : les outils, les données ou la relecture manquent encore. **Relecture :** non relue, pas encore vérifiée par un second contributeur.

**Type de preuve:** — · **Maturité:** exploratoire · **Validité du modèle:** simulé · **Validité externe:** non testée sur données réelles

| 🗂️ **En bref** | |
| :-- | :-- |
| 🎯 **Champ** | Cash games NLHE ; les décisions d'un joueur regroupées dans une taxonomie de spots qui s'excluent mutuellement ; perte d'EV par rapport à une politique de référence déclarée. |
| 🔢 **Quantificateur** | de prévalence — Une part, une fréquence ou une proportion dans une population (« environ 80 % »). |
| 💪 **Forme raisonnable la plus forte** | Environ 20 % des spots représentent environ 80 % de la perte d'EV récupérable d'un joueur, et les spots les plus fréquents doivent donc être étudiés en premier. |
| 🪶 **Formes plus faibles qui survivent** | — L'impact vaut fréquence fois perte par occurrence ; la priorité d'étude dépend aussi de la part récupérable et du temps d'étude, et la fréquence seule ne classe pas l'impact. |
| 🧪 **Méthode** | Arithmétique exacte sur un contre-exemple à deux spots (fréquence contre rang d'impact), un score de priorité sous des hypothèses d'apprentissage déclarées, des courbes de concentration sur des strates synthétiques, et une simulation avec graine de la façon dont le bruit d'estimation gonfle la concentration. Partie empirique : étude préenregistrée prévue sur des historiques de mains. |
| 📂 **Preuves** | [`examples/stat005_spot_priority.py`](../../examples/stat005_spot_priority.py) · [`tests/test_spots.py`](../../tests/test_spots.py) |
| 📚 **Références** | — |

#### 🧩 Sous-hypothèses

| sous-hypothèse | Quantificateur | Verdict | Type de preuve |
| :-- | :-- | :-- | :-- |
| **STAT-005-a** Environ 20 % des spots représentent environ 80 % de la perte d'EV récupérable. | de prévalence | ⚪ Non évalué | — |
| **STAT-005-b** Les spots les plus fréquents doivent être étudiés en premier. | universelle | 🔴 Contredit | contre-exemple · preuve |

<details>
<summary>📌 <b>Hypothèses dont dépend le verdict</b> (5)</summary>

1. Les spots forment une taxonomie où ils s'excluent mutuellement (position, street, type de pot, profondeur de tapis, historique d'actions) ; chaque décision appartient à exactement un spot.
2. La perte d'EV par décision est mesurée par rapport à une politique de référence déclarée (une approximation d'équilibre ou un modèle d'adversaire), comme un regret local avec le reste de la stratégie fixé ; les gains en amont et en aval ne sont pas additionnés.
3. Impact = fréquence pour 100 mains x perte moyenne par occurrence, en bb/100.
4. La part récupérable et les heures d'étude sont des hypothèses sur l'apprentissage, pas des mesures ; elles sont présentées séparément de l'estimation d'EV.
5. Le contre-exemple et les strates jouets sont des nombres synthétiques choisis pour l'illustration.

</details>

<!-- END GENERATED HEADER -->

## 💡 En une minute

> [!TIP]
> L'hypothèse a deux parties : *environ 20 % des spots représentent
> environ 80 % de la perte d'[EV](../../docs/GLOSSAIRE.md#expected-value) récupérable d'un joueur* (un énoncé sur de
> vrais joueurs), et *il faut donc étudier d'abord les spots les plus
> fréquents* (une règle pour choisir quoi étudier). La seconde partie
> tombe par la seule arithmétique : un spot vu **40 fois plus souvent**
> peut coûter **deux fois moins**. Et « quoi étudier d'abord » dépend
> aussi de la part d'une perte qu'on peut récupérer et du temps que cela
> prend, ce que les données d'EV ne mesurent pas. La partie empirique
> [80/20](../../docs/GLOSSAIRE.md#pareto) reste **ouverte** : pas encore de données réelles. À ne pas
> confondre avec [STAT-001](STAT-001.md), qui porte sur les profits entre
> **joueurs**.

## 📖 Les mots à connaître

| mot | sens, en termes simples |
| --- | --- |
| **spot** | un type de décision, par exemple « big blind face à un open du bouton, 100 bb de profondeur » |
| **fréquence** $f$ | à quelle fréquence le spot se présente, pour 100 mains |
| **perte par occurrence** $\ell$ | l'EV abandonnée en moyenne à chaque fois, en bb, par rapport à une stratégie de référence |
| **impact** | fréquence × perte par occurrence, en [bb/100](../../docs/GLOSSAIRE.md#winrate) : le seul de ces nombres qu'on peut comparer et additionner d'un spot à l'autre |
| **part récupérable** $r$ | la partie de la perte qu'un joueur corrigerait réellement en étudiant (une hypothèse) |
| **heures d'étude** $h$ | le temps nécessaire pour la corriger (une hypothèse) |
| **strate** | un groupe de spots traité comme un seul dans l'analyse |
| [**courbe de concentration**](../../docs/GLOSSAIRE.md#concentration-curve) | la part de la perte totale portée par les x % de strates du haut, classées par impact |

## 🧮 Les maths

Pour chaque spot $i$ :

```math
\underbrace{\text{impact}_i = f_i \cdot \ell_i}_{\text{bb/100}}
\qquad\qquad
\underbrace{\text{priorité}_i = \frac{f_i \cdot \ell_i \cdot r_i}{h_i}}_{\text{bb/100 récupérées par heure d'étude}}
```

Classer par $f_i$ seul donne le même ordre que l'impact seulement si
$\ell_i$ ne varie pas, et le même ordre que la priorité seulement si
$\ell_i r_i / h_i$ ne varie pas. Aucune des deux conditions n'est vraie en
général.

**Concentration.** On classe les $n$ strates par impact,
$I_{(1)} \ge I_{(2)} \ge \dots$ La part portée par la fraction $x$ du haut
vaut

```math
C(x) = \frac{\sum_{k \le xn} I_{(k)}}{\sum_{k \le n} I_{(k)}},
\qquad C(x) = x \text{ quand toutes les strates sont égales.}
```

« 80/20 » est l'énoncé $C(0.2) \approx 0.8$. $C$ dépend de la façon dont
les spots sont regroupés en strates, donc le regroupement doit être fixé
avant de voir les données.

<details>
<summary>🔎 Pourquoi le bruit gonfle la concentration</summary>

Prenons $n$ strates de **même** impact réel $\mu$, donc $C(0.2) = 0.2$
exactement. Chacune est estimée avec un bruit [indépendant](../../docs/GLOSSAIRE.md#independence) :
$\hat I_k = \mu + \varepsilon_k$, avec des erreurs de moyenne nulle.
Classer par $\hat I$ met en tête les strates dont l'$\varepsilon$ s'est
trouvé le plus grand, donc la moyenne du cinquième du haut des $\hat I$
est **au-dessus** de $\mu$, alors que la moyenne générale reste $\mu$. Le
$C(0.2)$ apparent est donc au-dessus de 0.2, et l'écart grandit avec la
taille des erreurs, c'est-à-dire avec moins de décisions par strate. Il
ne disparaît que quand les erreurs diminuent. $\blacksquare$

</details>

## 📊 Les résultats

```mermaid
flowchart LR
    F["fréquence<br/>pour 100 mains"] --> I["impact<br/>bb/100"]
    L["perte par<br/>occurrence (bb)"] --> I
    I --> R["récupérable<br/>bb/100"]
    RF["part récupérable<br/>(hypothèse)"] --> R
    R --> P["priorité<br/>bb/100 par heure d'étude"]
    H["heures d'étude<br/>(hypothèse)"] --> P
    classDef info fill:#ddf4ff,stroke:#0969da,color:#0d1117
    classDef warn fill:#fff8c5,stroke:#bf8700,color:#0d1117,stroke-dasharray: 5 5
    class F,L,I,R,P info
    class RF,H warn
```

Les cases jaunes en pointillés sont des **hypothèses sur l'apprentissage** :
les données d'EV mesurent l'impact, pas la part que l'étude en récupère.

### 1. La fréquence ne classe pas l'impact

| spot | fréquence pour 100 mains | perte par occurrence | impact |
| --- | ---: | ---: | ---: |
| spot fréquent | **20** | 0.1 bb | $\color{#1a7f37}{\textsf{2 bb/100}}$ |
| spot rare | 0.5 | **8 bb** | $\color{#cf222e}{\textsf{4 bb/100}}$ |

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#0969da"}}}}%%
xychart-beta
    title "Fréquence (pour 100 mains) contre impact (bb/100)"
    x-axis ["fréquent : fréquence", "rare : fréquence", "fréquent : impact", "rare : impact"]
    y-axis "valeur" 0 --> 22
    bar [20, 0.5, 2, 4]
```

Le spot fréquent se présente 40 fois plus souvent, et pourtant le spot
rare coûte deux fois plus pour 100 mains.

### 2. La priorité d'étude demande plus que l'impact

Avec les hypothèses de l'exemple (80 % de la perte du spot fréquent
récupérable en 2 heures, 50 % de celle du spot rare en 10 heures) :

| spot | impact | part récupérable | heures d'étude | priorité |
| --- | ---: | ---: | ---: | ---: |
| spot fréquent | 2.0 bb/100 | 0.8 | 2 | ✅ $\color{#1a7f37}{\textsf{0.80}}$ bb/100 par heure |
| spot rare | 4.0 bb/100 | 0.5 | 10 | $\color{#8c959f}{\textsf{0.20}}$ bb/100 par heure |

Cette fois, le spot fréquent repasse en premier. Si le spot rare était
plus facile à corriger (90 % en 2 heures), il passerait en premier. Ni
« étudier d'abord les spots fréquents » ni « étudier d'abord les spots
coûteux » ne vaut en général.

### 3. La concentration se mesure, elle ne se suppose pas

Dix strates synthétiques (perte évitable totale 6.58 bb/100), classées par
impact. Bleu : la courbe de concentration. Gris : strates égales.

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#0969da, #8c959f"}}}}%%
xychart-beta
    title "Part cumulée de la perte évitable (10 strates synthétiques)"
    x-axis "part des strates, classées par impact" ["0", "0.1", "0.2", "0.3", "0.4", "0.5", "0.6", "0.7", "0.8", "0.9", "1.0"]
    y-axis "part de la perte totale" 0 --> 1
    line [0, 0.18, 0.32, 0.46, 0.58, 0.70, 0.79, 0.88, 0.94, 0.97, 1.0]
    line [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
```

| question | réponse sur la table synthétique | ce que dirait 80/20 |
| --- | --- | --- |
| part portée par les 20 % de strates du haut | **32 %** | 80 % |
| strates nécessaires pour 80 % de la perte | les **61 %** du haut | 20 % |
| part portée par les 2 strates les plus fréquentes | **21 %** | — |
| part des 20 % du haut avec 5 strates plus grossières | **27 %** | — |

Ces nombres décrivent la table synthétique, pas de vrais joueurs. Ils
montrent ce qu'il faut calculer, et pourquoi le regroupement doit être
fixé à l'avance.

### 4. Le bruit crée de la concentration

Vingt strates de **même** perte réelle (vraie part des 20 % du haut :
20 %), estimées à partir de peu ou de beaucoup de décisions :

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#cf222e"}}}}%%
xychart-beta
    title "Part apparente des 20 % du haut pour 20 strates égales (%)"
    x-axis "décisions par strate" ["10", "100", "10 000", "vraie valeur"]
    y-axis "part (%)" 0 --> 50
    bar [43, 28, 21, 20]
```

Une vraie étude doit [préenregistrer](../../docs/GLOSSAIRE.md#pre-registration) comment elle traite les strates
clairsemées (par exemple en regroupant celles qui ont trop peu de
décisions, `pool_sparse`), les totaux nuls (aucune concentration ne peut
être calculée) et les décisions [corrélées](../../docs/GLOSSAIRE.md#correlation) ([erreurs types](../../docs/GLOSSAIRE.md#standard-error) par main ou par
session, comme dans [HEUR-001](HEUR-001.md)).

### Comment la partie empirique serait testée

1. Préenregistrer la taxonomie des spots, la politique de référence, la
   mesure de perte et le regroupement
   ([PROTOCOL](../../docs/PROTOCOL.md), section 4, en anglais).
2. Sur un [échantillon](../../docs/GLOSSAIRE.md#sample) de développement, estimer la fréquence et la perte
   conditionnelle par spot avec des intervalles ; regrouper les spots
   clairsemés selon la règle préenregistrée.
3. Sur un [échantillon de test](../../docs/GLOSSAIRE.md#hold-out) disjoint, présenter la courbe de
   concentration de la perte positive avec des intervalles, et sa
   sensibilité à la politique de référence, à la population et au
   regroupement.
4. Présenter l'impact séparément de la part récupérable supposée et du
   coût d'étude.
5. Une affirmation sur l'**efficacité de l'apprentissage** (« étudier
   d'abord les spots fréquents améliore les résultats plus vite »)
   demande une comparaison prospective et contrôlée des performances avant
   et après l'étude. Les pertes observées seules ne peuvent pas le
   montrer.

### Totaux indéfinis

La concentration est indéfinie, ni nulle ni égale à un, quand aucun spot n'a de
contribution positive ; un intervalle n'est rapporté que si au moins 90 % des
rééchantillonnages par grappes sont définis, et il est alors conditionnel. Le
classement par fréquence n'est pas affecté : il reste un classement par *f*,
pas par impact.

## ⚖️ Verdict

> [!NOTE]
> **Ouvert** pour l'énoncé empirique 80/20 : aucune donnée réelle n'a été
> analysée. Le passage de la fréquence à la priorité d'étude a un
> **contre-exemple mathématique** : un spot vu 20 fois pour 100 mains à
> 0.1 bb (2 bb/100) coûte moins qu'un spot vu 0.5 fois à 8 bb
> (4 bb/100). La priorité d'étude dépend en plus d'hypothèses (part
> récupérable, temps d'étude) qui peuvent inverser le classement dans un
> sens comme dans l'autre. C'est un énoncé sur l'arithmétique et la
> mesure, pas sur de vrais joueurs ni sur une façon d'étudier.

## ❓ Questions ouvertes

* La concentration empirique de la perte évitable par limite et par
  format, sur des historiques de mains anonymisés (intégration de FPDB-3,
  feuille de route).
* La sensibilité du classement à la politique de référence.
* Une étude contrôlée des résultats d'apprentissage.

## 🔁 Reproduire

```bash
python examples/stat005_spot_priority.py
python -m pytest tests/test_spots.py
```
