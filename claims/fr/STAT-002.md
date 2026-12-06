<!--
+++
id = "STAT-002"
source = "6318f70dd404"
title = "Quelques milliers de mains révèlent votre vrai winrate"
claim = "Après quelques milliers (ou quelques dizaines de milliers) de mains, vos résultats montrent votre vrai winrate."
strongest_form = "Après quelques milliers de mains, l'intervalle de confiance du winrate est assez étroit pour dire si un joueur est gagnant."
weaker_forms = [
  "L'intervalle se resserre comme la racine carrée du nombre de mains : quelques milliers de mains ne bornent le winrate qu'à plusieurs bb/100, ce qui ne tranche rien sur les petits avantages.",
]
scope = "Cash games ; NLHE avec un écart type illustratif de 100 bb/100."
method = "Demi-largeur de l'intervalle de confiance en formule fermée : z * écart type / sqrt(mains / 100)."
assumptions = [
  "Les mains sont indépendantes, avec un vrai winrate fixe (les vrais winrates dérivent).",
  "Approximation normale pour le total sur beaucoup de mains.",
  "Écart type de 100 bb/100 ; la formule accepte n'importe quelle valeur.",
]
+++
-->
<!-- BEGIN GENERATED HEADER: edit the front matter above, then run `python -m poker_claims_lab render` -->
<div align="center">

# STAT-002 · Quelques milliers de mains révèlent votre vrai winrate

<img alt="verdict: Conditionnel" src="https://img.shields.io/badge/verdict-Conditionnel-bf8700?style=for-the-badge"> <img alt="relecture: non relue" src="https://img.shields.io/badge/relecture-non_relue-8c959f?style=for-the-badge">

[← toutes les fiches](README.md) · [comment les verdicts sont établis (en anglais)](../../docs/PROTOCOL.md) · [📘 glossaire](../../docs/GLOSSAIRE.md) · [🇬🇧 English version](../STAT-002.md)

</div>

> 💬 **Affirmation testée**
>
> *Après quelques milliers (ou quelques dizaines de milliers) de mains, vos résultats montrent votre vrai winrate.*

**Verdict :** 🟠 **Conditionnel**. Vrai seulement sous les hypothèses listées dans la fiche. **Relecture :** non relue, pas encore vérifiée par un second contributeur.

**Type de preuve:** preuve · simulation · **Maturité:** provisoire · **Validité du modèle:** approché · **Validité externe:** non testée sur données réelles

| 🗂️ **En bref** | |
| :-- | :-- |
| 🎯 **Champ** | Cash games ; NLHE avec un écart type illustratif de 100 bb/100. |
| 🔢 **Quantificateur** | comparative — Un classement ou une comparaison entre politiques (« X bat Y »). |
| 💪 **Forme raisonnable la plus forte** | Après quelques milliers de mains, l'intervalle de confiance du winrate est assez étroit pour dire si un joueur est gagnant. |
| 🪶 **Formes plus faibles qui survivent** | — L'intervalle se resserre comme la racine carrée du nombre de mains : quelques milliers de mains ne bornent le winrate qu'à plusieurs bb/100, ce qui ne tranche rien sur les petits avantages. |
| 🧪 **Méthode** | Demi-largeur de l'intervalle de confiance en formule fermée : z * écart type / sqrt(mains / 100). |
| 📂 **Preuves** | [`examples/variance_long_run.py`](../../examples/variance_long_run.py) · [`tests/test_models.py`](../../tests/test_models.py) · [`tests/test_sheet_maths.py`](../../tests/test_sheet_maths.py) |
| 📚 **Références** | — |

<details>
<summary>📌 <b>Hypothèses dont dépend le verdict</b> (3)</summary>

1. Les mains sont indépendantes, avec un vrai winrate fixe (les vrais winrates dérivent).
2. Approximation normale pour le total sur beaucoup de mains.
3. Écart type de 100 bb/100 ; la formule accepte n'importe quelle valeur.

</details>

<!-- END GENERATED HEADER -->

## 💡 En une minute

> [!TIP]
> « Je suis à 5 bb/100 sur 50 000 mains, donc je suis gagnant. » Pas si
> vite : avec les variations habituelles du no-limit, ce résultat est
> compatible avec n'importe quoi entre **perdre 3.8** et **gagner 13.8**
> bb/100. La précision d'un winrate ne progresse qu'avec la **racine
> carrée** du nombre de mains : quatre fois plus de mains pour deux fois
> plus de précision. Cerner un winrate à ± 1 bb/100 près demande presque
> **4 millions** de mains.

## 📖 Les mots à connaître

| mot | sens, en termes simples |
| --- | --- |
| [**winrate**](../../docs/GLOSSAIRE.md#winrate) | le résultat moyen, en big blinds pour 100 mains (bb/100) |
| [**écart type**](../../docs/GLOSSAIRE.md#standard-deviation) $\sigma$ | la variation typique des résultats sur 100 mains ; ici 100 bb/100, un ordre de grandeur courant en no-limit hold'em |
| **[intervalle de confiance](../../docs/GLOSSAIRE.md#confidence-interval) à 95 %** | un intervalle construit pour contenir le vrai winrate dans 95 % des [échantillons](../../docs/GLOSSAIRE.md#sample) |
| **demi-largeur** $m$ | la partie « ± » de l'intervalle : sa précision |
| **taille d'échantillon** $n$ | le nombre de mains jouées |

## 🧮 Les maths

Sur $n$ mains, il y a $n/100$ blocs de 100 mains. Le winrate moyen
$\bar x$ a une [erreur type](../../docs/GLOSSAIRE.md#standard-error) $\sigma / \sqrt{n/100}$, et l'intervalle à 95 %
vaut

```math
\bar x \;\pm\; 1.96 \cdot \frac{\sigma}{\sqrt{n/100}} .
```

Pour obtenir une demi-largeur de $m$ bb/100, on résout en $n$ :

```math
n = 100 \cdot \left( \frac{1.96\,\sigma}{m} \right)^{2} .
```

Diviser $m$ par deux multiplie $n$ par **quatre** : la précision coûte cher.

<details>
<summary>🔎 D'où vient la formule</summary>

Le résultat de chaque bloc de 100 mains a une moyenne $\mu$ (le vrai
winrate) et un écart type $\sigma$. La moyenne de $k = n/100$ blocs
[indépendants](../../docs/GLOSSAIRE.md#independence) a une [variance](../../docs/GLOSSAIRE.md#variance) $\sigma^2 / k$, donc un écart type
$\sigma/\sqrt k$. D'après le [théorème central limite](../../docs/GLOSSAIRE.md#central-limit-theorem), elle est à peu près
normale, donc elle tombe à moins de $1.96$ écarts types de $\mu$ 95 % du
temps. En renversant l'énoncé, on obtient l'intervalle autour de $\bar x$.
En posant $1.96 \sigma/\sqrt{k} = m$, on obtient $k = (1.96 \sigma/m)^2$,
c'est-à-dire la seconde formule. $\blacksquare$

</details>

## 📊 Les résultats

**Mains nécessaires** ($\sigma$ = 100 bb/100) :

| précision voulue | mains nécessaires | |
| --- | --- | --- |
| ± 10 bb/100 | 38 415 | ✅ quelques mois de jeu |
| ± 5 bb/100 | 153 659 | ⚠️ |
| ± 2 bb/100 | 960 365 | ⚠️ |
| ± 1 bb/100 | 3 841 459 | ❌ des années, pendant lesquelles le vrai winrate change |

**L'exemple.** 5 bb/100 sur 50 000 mains :
$5 \pm 1.96 \times 100 / \sqrt{500} = 5 \pm 8.8$, donc l'intervalle vaut
$\color{#cf222e}{\textsf{[-3.8,}}$ $\color{#1a7f37}{\textsf{+13.8]}}$
bb/100. Il contient 0 : les données ne permettent pas d'exclure un joueur
perdant.

Comment le ± diminue avec le volume :

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#0969da"}}}}%%
xychart-beta
    title "Demi-largeur de l'intervalle à 95 % (bb/100), écart type 100 bb/100"
    x-axis "mains" ["10k", "25k", "50k", "100k", "250k", "500k", "1M"]
    y-axis "± bb/100" 0 --> 20
    line [19.6, 12.4, 8.77, 6.2, 3.92, 2.77, 1.96]
```

```mermaid
flowchart LR
    R["Winrate observé<br/>+5 bb/100<br/>sur 50k mains"] --> I["Intervalle à 95 %<br/>−3.8 à +13.8"]
    I --> Q{"Contient 0 ?"}
    Q -->|"oui"| U["Gagnant non démontré"]
    Q -->|"non"| W["Gagnant, avec 95 % de confiance"]
    classDef warn fill:#fff8c5,stroke:#bf8700,color:#0d1117
    classDef good fill:#dafbe1,stroke:#1a7f37,color:#0d1117
    class U warn
    class W good
```

## ⚖️ Verdict

> [!WARNING]
> **Conditionnel.** L'échantillon nécessaire dépend de l'écart type et de
> la précision voulue. Avec la variance typique du no-limit, quelques
> dizaines de milliers de mains ne séparent que de très grosses
> différences de winrate ; ± 1 bb/100 demande des millions de mains,
> pendant lesquelles le vrai winrate lui-même change.

## ❓ Questions ouvertes

Utiliser les écarts types par joueur tirés des données FPDB-3 au lieu
d'une valeur illustrative ; tenir compte des résultats ajustés au all-in.

## 🔁 Reproduire

```bash
python examples/variance_long_run.py
python -m pytest tests/test_models.py tests/test_sheet_maths.py
```
