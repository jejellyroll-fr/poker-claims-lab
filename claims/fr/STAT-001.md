<!--
+++
id = "STAT-001"
source = "8dac509ad72f"
title = "La concentration de Pareto des profits montre le talent"
claim = "Environ 20 % des joueurs gagnent environ 80 % des profits au poker, et cette concentration reflète le talent."
strongest_form = "Les profits sont concentrés — environ 20 % des joueurs en détiennent environ 80 % — et cette concentration prouve des différences de compétence."
weaker_forms = [
  "La concentration des profits apparaît sans aucune compétence quand la variance par main ou la taille d'échantillon diffère entre joueurs ; la concentration seule ne permet pas d'identifier la compétence.",
]
scope = "Populations de joueurs de cash game en ligne."
method = "Simuler des populations sans talent pour obtenir la distribution sous l'hypothèse nulle ; prévu : mesurer la concentration et la persistance dans des données réelles."
assumptions = [
  "Les totaux par joueur sont à peu près normaux (théorème central limite), écart type 100 bb/100.",
  "Les joueurs simulés sont indépendants ; le rake est ignoré.",
]
+++
-->
<!-- BEGIN GENERATED HEADER: edit the front matter above, then run `python -m poker_claims_lab render` -->
<div align="center">

# STAT-001 · La concentration de Pareto des profits montre le talent

<img alt="verdict: Non évalué" src="https://img.shields.io/badge/verdict-Non_%C3%A9valu%C3%A9-8c959f?style=for-the-badge"> <img alt="relecture: non relue" src="https://img.shields.io/badge/relecture-non_relue-8c959f?style=for-the-badge">

[← toutes les fiches](README.md) · [comment les verdicts sont établis (en anglais)](../../docs/PROTOCOL.md) · [📘 glossaire](../../docs/GLOSSAIRE.md) · [🇬🇧 English version](../STAT-001.md)

</div>

> 💬 **Affirmation testée**
>
> *Environ 20 % des joueurs gagnent environ 80 % des profits au poker, et cette concentration reflète le talent.*

**Verdict :** ⚪ **Non évalué**. Pas encore évalué : les outils, les données ou la relecture manquent encore. **Relecture :** non relue, pas encore vérifiée par un second contributeur.

**Type de preuve:** — · **Maturité:** exploratoire · **Validité du modèle:** simulé · **Validité externe:** non testée sur données réelles

| 🗂️ **En bref** | |
| :-- | :-- |
| 🎯 **Champ** | Populations de joueurs de cash game en ligne. |
| 🔢 **Quantificateur** | de prévalence — Une part, une fréquence ou une proportion dans une population (« environ 80 % »). |
| 💪 **Forme raisonnable la plus forte** | Les profits sont concentrés — environ 20 % des joueurs en détiennent environ 80 % — et cette concentration prouve des différences de compétence. |
| 🪶 **Formes plus faibles qui survivent** | — La concentration des profits apparaît sans aucune compétence quand la variance par main ou la taille d'échantillon diffère entre joueurs ; la concentration seule ne permet pas d'identifier la compétence. |
| 🧪 **Méthode** | Simuler des populations sans talent pour obtenir la distribution sous l'hypothèse nulle ; prévu : mesurer la concentration et la persistance dans des données réelles. |
| 📂 **Preuves** | [`examples/zero_skill_pareto.py`](../../examples/zero_skill_pareto.py) · [`tests/test_models.py`](../../tests/test_models.py) · [`tests/test_sheet_maths.py`](../../tests/test_sheet_maths.py) |
| 📚 **Références** | [Potter van Loon et al. (2015)](https://doi.org/10.1371/journal.pone.0115479) |

<details>
<summary>📌 <b>Hypothèses dont dépend le verdict</b> (2)</summary>

1. Les totaux par joueur sont à peu près normaux (théorème central limite), écart type 100 bb/100.
2. Les joueurs simulés sont indépendants ; le rake est ignoré.

</details>

<!-- END GENERATED HEADER -->

## 💡 En une minute

> [!TIP]
> « 20 % des joueurs prennent 80 % des profits, donc ils doivent être
> meilleurs. » Dans une population simulée où **personne n'a le moindre
> talent**, les 20 % du haut prennent quand même environ **70 %** de tous
> les profits. Ce n'est pas un accident de la simulation : pour de la pure
> chance, une courte formule donne $e^{-z^2/2} \approx 0.70$. La
> concentration est ce que produit la chance. Le signe du talent, c'est la
> **persistance** : les mêmes joueurs qui gagnent de nouveau sur une autre
> période.

## 📖 Les mots à connaître

| mot | sens, en termes simples |
| --- | --- |
| **règle des [80/20](../../docs/GLOSSAIRE.md#pareto)** (Pareto) | l'idée qu'une petite partie des gens récolte l'essentiel d'un total |
| **profits** | ici, la somme des résultats de tous les joueurs gagnants ; les résultats des perdants ne sont pas comptés |
| **sans talent** | le vrai winrate de chaque joueur vaut exactement 0 : les résultats ne diffèrent que par la chance |
| [**bb/100**](../../docs/GLOSSAIRE.md#winrate) | big blinds gagnées pour 100 mains, l'unité habituelle de winrate |
| [**écart type**](../../docs/GLOSSAIRE.md#standard-deviation) | la taille typique de la variation aléatoire d'un résultat ; environ 100 bb/100 en no-limit hold'em |
| [**persistance**](../../docs/GLOSSAIRE.md#persistence) | la corrélation entre les résultats des mêmes joueurs sur deux périodes séparées. 0 = aucun lien, 1 = classement identique |
| [**corrélation**](../../docs/GLOSSAIRE.md#correlation) $r$ | un nombre entre −1 et 1 qui mesure à quel point deux listes varient ensemble |

## 🧮 Les maths

**La concentration sous la pure chance.** Sans talent, le résultat d'un
joueur après beaucoup de mains est [à peu près normal](../../docs/GLOSSAIRE.md#normal-distribution), de moyenne 0 et de
dispersion $\sigma$ (la même pour tous). Soit $z_{0.8} \approx 0.8416$ le
point au-dessus duquel se trouvent les 20 % du haut d'une loi normale
centrée réduite. Les 20 % du haut prennent alors cette part de tous les
profits :

```math
\text{part}_{20\%} = \frac{\mathbb E[X \,;\, X \gt z_{0.8}\,\sigma]}{\mathbb E[X \,;\, X \gt 0]}
= \frac{\varphi(z_{0.8})}{\varphi(0)} = e^{-z_{0.8}^2/2} \approx 0.702 .
```

$\sigma$ se simplifie : les 70 % ne dépendent ni du nombre de mains, ni des
limites, ni de la [variance](../../docs/GLOSSAIRE.md#variance). **Toute** population sans talent le montre.

**La persistance.** Si le winrate observé d'un joueur est son vrai winrate
plus un bruit [indépendant](../../docs/GLOSSAIRE.md#independence), la corrélation entre deux périodes vaut

```math
r = \frac{\mathrm{Var}(\text{vrais winrates})}{\mathrm{Var}(\text{vrais winrates}) + \mathrm{Var}(\text{bruit})}.
```

Sans talent, le numérateur est nul, donc $r = 0$. Avec 10 % des joueurs à
+5 bb/100 et les autres à 0 : variance des vrais winrates
$0.1 \times 0.9 \times 5^2 = 2.25$, variance du bruit sur 50 000 mains
$100^2 / 500 = 20$, donc $r \approx 0.10$.

<details>
<summary>🔎 Preuve de la formule de concentration</summary>

Pour $X \sim \mathcal N(0, \sigma^2)$, de densité $\frac{1}{\sigma}\varphi(x/\sigma)$,
et tout $a \ge 0$ :

```math
\mathbb E[X \,;\, X > a] = \int_a^\infty x \,\tfrac{1}{\sigma}\varphi(x/\sigma)\,dx
= \sigma \int_{a/\sigma}^\infty t\,\varphi(t)\,dt = \sigma\,\varphi(a/\sigma),
```

car $\varphi'(t) = -t \varphi(t)$. En prenant $a = z_{0.8}\sigma$ pour les
20 % du haut et $a = 0$ pour tous les gagnants, le rapport vaut
$\varphi(z_{0.8})/\varphi(0) = e^{-z_{0.8}^2/2}$. $\blacksquare$

**Persistance.** Écrivons les résultats des deux périodes $T + N_1$ et
$T + N_2$, avec le vrai winrate $T$ et des bruits indépendants de variance
$\sigma_N^2$. Alors $\mathrm{Cov} = \mathrm{Var}(T)$ et chaque
variance vaut $\mathrm{Var}(T) + \sigma_N^2$, ce qui donne la
formule. $\blacksquare$

</details>

## 📊 Les résultats

Simulation : 10 000 joueurs, 50 000 mains chacun, écart type 100 bb/100,
deux périodes indépendantes.

| population | part des profits des 20 % du haut | persistance $r$ | formule |
| --- | --- | --- | --- |
| personne n'a d'avantage | ⚠️ **70 %** | $\color{#8c959f}{\textsf{-0.010}}$ | 70.2 %, $r = 0$ |
| 10 % des joueurs à +5 bb/100 | ⚠️ **67 %** | $\color{#1a7f37}{\textsf{+0.093}}$ | $r \approx 0.10$ |

```mermaid
pie showData
    title Sans talent : part de tous les profits (%)
    "Les 20 % du haut" : 70
    "Les autres gagnants" : 30
```

```mermaid
flowchart LR
    C["Profits concentrés<br/>sur quelques joueurs"] --> Q{"Les mêmes joueurs<br/>en tête à la période suivante ?"}
    Q -->|"non (r ≈ 0)"| L["La chance l'explique"]
    Q -->|"oui (r nettement > 0)"| S["Signe de talent"]
    classDef warn fill:#fff8c5,stroke:#bf8700,color:#0d1117
    classDef bad fill:#ffebe9,stroke:#cf222e,color:#0d1117
    classDef good fill:#dafbe1,stroke:#1a7f37,color:#0d1117
    class C warn
    class L bad
    class S good
```

Même avec un vrai avantage, la persistance est **faible** à 50 000 mains
($r \approx 0.1$) : la variance du bruit (20) écrase celle du talent
(2.25). La persistance est le test qu'utilisent Potter van Loon et al.
(2015) sur des données réelles.

## ⚖️ Verdict

> [!NOTE]
> **Ouvert.** La simulation et la formule montrent que la concentration
> *seule* n'est pas une preuve de talent : la chance donne environ 70 %
> aux 20 % du haut dans toute population sans talent. Savoir si les
> populations réelles montrent un partage 20/80, et quelle part en
> persiste, demande des historiques de mains (intégration de FPDB-3,
> feuille de route P1).

## ❓ Questions ouvertes

* La concentration et la persistance dans des données réelles, par
  limite et par année.
* L'effet du rake, qui pousse le résultat médian sous zéro.

## 🔁 Reproduire

```bash
python examples/zero_skill_pareto.py
python -m pytest tests/test_models.py tests/test_sheet_maths.py
```
