<!--
+++
id = "COMPLEX-001"
source = "ad59c082af5e"
title = "Les jeux plus complexes donnent de plus gros avantages"
claim = "Plus une variante de poker est complexe, plus l'avantage d'un joueur habile est nécessairement grand."
strongest_form = "Plus une variante est complexe (plus d'options de mise, tapis plus profonds, plus de joueurs), plus l'avantage disponible pour le meilleur joueur est grand."
weaker_forms = [
  "La taille de l'avantage dépend de la fréquence des erreurs adverses et de la valeur de chaque décision ; la complexité peut ajouter des décisions tout en ajoutant de la variance et en réduisant la valeur de chaque spot.",
]
scope = "Jeux à deux joueurs ; calculé exactement au poker de Kuhn."
method = "Avantage exact de la meilleure réponse au poker de Kuhn (12 ensembles d'information) face à des adversaires simples hors équilibre."
assumptions = [
  "L'avantage désigne les jetons espérés par main face à un adversaire donné.",
  "La complexité est mesurée par la taille du jeu (nombre d'ensembles d'information).",
]
+++
-->
<!-- BEGIN GENERATED HEADER: edit the front matter above, then run `python -m poker_claims_lab render` -->
<div align="center">

# COMPLEX-001 · Les jeux plus complexes donnent de plus gros avantages

<img alt="verdict: Contredit" src="https://img.shields.io/badge/verdict-Contredit-cf222e?style=for-the-badge"> <img alt="relecture: non relue" src="https://img.shields.io/badge/relecture-non_relue-8c959f?style=for-the-badge">

[← toutes les fiches](README.md) · [comment les verdicts sont établis (en anglais)](../../docs/PROTOCOL.md) · [📘 glossaire](../../docs/GLOSSAIRE.md) · [🇬🇧 English version](../COMPLEX-001.md)

</div>

> 💬 **Affirmation testée**
>
> *Plus une variante de poker est complexe, plus l'avantage d'un joueur habile est nécessairement grand.*

**Verdict :** 🔴 **Contredit**. Des preuves reproductibles contredisent l'affirmation telle qu'elle est formulée, dans son champ. **Relecture :** non relue, pas encore vérifiée par un second contributeur.

**Type de preuve:** preuve · contre-exemple · **Maturité:** provisoire · **Validité du modèle:** exact · **Validité externe:** non testée sur données réelles

| 🗂️ **En bref** | |
| :-- | :-- |
| 🎯 **Champ** | Jeux à deux joueurs ; calculé exactement au poker de Kuhn. |
| 🔢 **Quantificateur** | comparative — Un classement ou une comparaison entre politiques (« X bat Y »). |
| 💪 **Forme raisonnable la plus forte** | Plus une variante est complexe (plus d'options de mise, tapis plus profonds, plus de joueurs), plus l'avantage disponible pour le meilleur joueur est grand. |
| 🪶 **Formes plus faibles qui survivent** | — La taille de l'avantage dépend de la fréquence des erreurs adverses et de la valeur de chaque décision ; la complexité peut ajouter des décisions tout en ajoutant de la variance et en réduisant la valeur de chaque spot. |
| 🧪 **Méthode** | Avantage exact de la meilleure réponse au poker de Kuhn (12 ensembles d'information) face à des adversaires simples hors équilibre. |
| 📂 **Preuves** | [`examples/kuhn_gto_vs_best_response.py`](../../examples/kuhn_gto_vs_best_response.py) · [`tests/test_kuhn.py`](../../tests/test_kuhn.py) |
| 📚 **Références** | [Kuhn (1950)](https://doi.org/10.1515/9781400881727-010) |

<details>
<summary>📌 <b>Hypothèses dont dépend le verdict</b> (2)</summary>

1. L'avantage désigne les jetons espérés par main face à un adversaire donné.
2. La complexité est mesurée par la taille du jeu (nombre d'ensembles d'information).

</details>

<!-- END GENERATED HEADER -->

## 💡 En une minute

> [!TIP]
> Un **avantage** n'est pas une propriété d'un jeu : c'est une propriété
> de **deux stratégies qui s'affrontent**. Le [poker de Kuhn](../../docs/GLOSSAIRE.md#kuhn-poker) n'a que 12
> points de décision, et pourtant un joueur bien adapté gagne
> $\color{#1a7f37}{\textsf{+0.333}}$ jeton par main face à un joueur
> téméraire, un écart de près de 0.39 jeton avec une ante de 1. Et dans un
> jeu de *n'importe quelle* taille, deux joueurs qui utilisent la même
> stratégie ont un avantage **nul**. La complexité rend peut-être les
> erreurs plus fréquentes, mais c'est une question sur les joueurs, à
> mesurer, pas une conséquence mathématique.

## 📖 Les mots à connaître

| mot | sens, en termes simples |
| --- | --- |
| **avantage** | ce qu'un joueur gagne en moyenne contre un autre, par main, ici en jetons |
| [**ensemble d'information**](../../docs/GLOSSAIRE.md#information-set) | un point de décision tel que le joueur le voit : sa carte et les actions passées. Le poker de Kuhn en a 12 |
| **jeu symétrique** | un jeu où les deux places sont identiques une fois que les joueurs échangent leurs places (rotation du bouton) |
| [**meilleure réponse**](../../docs/GLOSSAIRE.md#best-response) | la stratégie la plus rentable face à une stratégie adverse fixée |
| [**valeur du jeu**](../../docs/GLOSSAIRE.md#game-value) | le résultat de J1 quand les deux jouent l'[équilibre](../../docs/GLOSSAIRE.md#nash-equilibrium) ; au Kuhn, −1/18 ≈ −0.0556 |

## 🧮 Les maths

Notons $u(s, t)$ ce que la stratégie $s$ gagne par main contre la stratégie
$t$. L'avantage dépend des **deux** arguments : le jeu fixe seulement la
fonction $u$, pas les valeurs qu'elle prend.

**Stratégies égales, avantage nul.** Dans un jeu à deux joueurs et à somme
nulle où les joueurs alternent les places, un joueur qui utilise $s$
contre un adversaire qui utilise aussi $s$ gagne en moyenne, sur une
rotation :

```math
\text{avantage}(s, s) = \tfrac12 \bigl(u_{\text{place 1}}(s, s) + u_{\text{place 2}}(s, s)\bigr)
= \tfrac12 \bigl(u_{\text{place 1}}(s, s) - u_{\text{place 1}}(s, s)\bigr) = 0 .
```

C'est vrai pour le poker de Kuhn comme pour le no-limit hold'em : la
taille du jeu n'intervient jamais.

<details>
<summary>🔎 Preuve</summary>

[Somme nulle](../../docs/GLOSSAIRE.md#zero-sum) signifie qu'à chaque main le joueur en place 2 gagne
exactement ce que perd le joueur en place 1 :
$u_{\text{place 2}}(s, t) = -u_{\text{place 1}}(t, s)$ (le joueur en
place 1 est maintenant celui qui utilise $t$). Avec $t = s$, cela donne
$u_{\text{place 2}}(s, s) = -u_{\text{place 1}}(s, s)$, et la moyenne des
deux places vaut 0. $\blacksquare$

</details>

## 📊 Les résultats

Poker de Kuhn, meilleure réponse de J1 face à trois stratégies de J2
(jetons par main ; la valeur du jeu est −0.0556) :

| J2 joue | la meilleure réponse de J1 gagne | avantage au-delà de la valeur du jeu |
| --- | --- | --- |
| mise et paie toujours | $\color{#1a7f37}{\textsf{+0.3333}}$ | ✅ +0.3889 |
| ne bluffe jamais, ne paie qu'avec K | $\color{#1a7f37}{\textsf{+0.1667}}$ | ✅ +0.2222 |
| équilibre | −0.0556 | ⚪ 0 |

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#1a7f37"}}}}%%
xychart-beta
    title "Avantage au-delà de la valeur du jeu au poker de Kuhn (12 ensembles d'information)"
    x-axis ["J2 toujours agressif", "J2 ne bluffe jamais", "J2 à l'équilibre"]
    y-axis "jetons par main" 0 --> 0.4
    bar [0.3889, 0.2222, 0]
```

Un gros avantage demande une grosse **erreur** d'un des joueurs, pas un
gros jeu :

```mermaid
flowchart LR
    G["Jeu complexe<br/>(PLO, jeux mixtes)"] -.->|"peut-être : à mesurer<br/>sur de vrais joueurs"| M["Erreurs plus<br/>nombreuses ou plus grosses"]
    M --> E["Avantages plus gros"]
    K["Tout petit jeu<br/>(Kuhn, 12 décisions)"] -->|"prouvé ci-dessus"| E2["Gros avantage quand<br/>un joueur joue mal"]
    S["Même stratégie<br/>des deux côtés"] -->|"prouvé ci-dessus"| Z["Avantage nul,<br/>quel que soit le jeu"]
    classDef warn fill:#fff8c5,stroke:#bf8700,color:#0d1117
    classDef good fill:#dafbe1,stroke:#1a7f37,color:#0d1117
    classDef info fill:#ddf4ff,stroke:#0969da,color:#0d1117
    class G,M,E warn
    class K,E2 good
    class S,Z info
```

## ⚖️ Verdict

> [!CAUTION]
> **Contre-exemple** à l'affirmation universelle. La complexité ne crée
> pas d'avantage à elle seule : un tout petit jeu permet un gros avantage,
> et tout jeu donne un avantage nul entre stratégies égales. Ce qui reste,
> comme question empirique ouverte : dans les populations réelles, la
> dispersion des [winrates](../../docs/GLOSSAIRE.md#winrate) augmente-t-elle avec la complexité du jeu ?

## ❓ Questions ouvertes

Comparer la dispersion des winrates entre variantes dans des historiques
de mains, à des limites comparables et, si possible, avec les mêmes
joueurs.

## 🔁 Reproduire

```bash
python examples/kuhn_gto_vs_best_response.py
python -m pytest tests/test_kuhn.py
```
