<!--
+++
id = "STAT-003"
source = "90aeb007a2fa"
title = "La variance disparaît sur le long terme"
claim = "Sur le long terme, la variance disparaît et les résultats convergent vers l'espérance."
strongest_form = "Sur un nombre de mains suffisamment grand, la variance cesse de compter et les résultats convergent vers l'espérance."
weaker_forms = [
  "Les écarts relatifs diminuent comme un sur la racine carrée du nombre de mains, mais les écarts absolus en jetons augmentent ; aucun échantillon fini ne supprime la variance.",
]
scope = "Cash games, résultats totaux d'un joueur."
method = "Dispersion en formule fermée du résultat total et probabilité d'être loin sous l'espérance quand l'échantillon grandit."
assumptions = [
  "Les mains sont indépendantes, avec un vrai winrate fixe de 2 bb/100 et un écart type de 100 bb/100.",
  "Approximation normale pour le total sur beaucoup de mains.",
]
+++
-->
<!-- BEGIN GENERATED HEADER: edit the front matter above, then run `python -m poker_claims_lab render` -->
<div align="center">

# STAT-003 · La variance disparaît sur le long terme

<img alt="verdict: Contredit" src="https://img.shields.io/badge/verdict-Contredit-cf222e?style=for-the-badge"> <img alt="relecture: non relue" src="https://img.shields.io/badge/relecture-non_relue-8c959f?style=for-the-badge">

[← toutes les fiches](README.md) · [comment les verdicts sont établis (en anglais)](../../docs/PROTOCOL.md) · [📘 glossaire](../../docs/GLOSSAIRE.md) · [🇬🇧 English version](../STAT-003.md)

</div>

> 💬 **Affirmation testée**
>
> *Sur le long terme, la variance disparaît et les résultats convergent vers l'espérance.*

**Verdict :** 🔴 **Contredit**. Des preuves reproductibles contredisent l'affirmation telle qu'elle est formulée, dans son champ. **Relecture :** non relue, pas encore vérifiée par un second contributeur.

**Type de preuve:** preuve · contre-exemple · simulation · **Maturité:** provisoire · **Validité du modèle:** exact · **Validité externe:** non testée sur données réelles

| 🗂️ **En bref** | |
| :-- | :-- |
| 🎯 **Champ** | Cash games, résultats totaux d'un joueur. |
| 🔢 **Quantificateur** | universelle — Tous les cas du champ (« toujours », « n'importe quel », « jamais »). Un seul contre-exemple la réfute. |
| 💪 **Forme raisonnable la plus forte** | Sur un nombre de mains suffisamment grand, la variance cesse de compter et les résultats convergent vers l'espérance. |
| 🪶 **Formes plus faibles qui survivent** | — Les écarts relatifs diminuent comme un sur la racine carrée du nombre de mains, mais les écarts absolus en jetons augmentent ; aucun échantillon fini ne supprime la variance. |
| 🧪 **Méthode** | Dispersion en formule fermée du résultat total et probabilité d'être loin sous l'espérance quand l'échantillon grandit. |
| 📂 **Preuves** | [`examples/variance_long_run.py`](../../examples/variance_long_run.py) · [`tests/test_models.py`](../../tests/test_models.py) · [`tests/test_sheet_maths.py`](../../tests/test_sheet_maths.py) |
| 📚 **Références** | — |

<details>
<summary>📌 <b>Hypothèses dont dépend le verdict</b> (2)</summary>

1. Les mains sont indépendantes, avec un vrai winrate fixe de 2 bb/100 et un écart type de 100 bb/100.
2. Approximation normale pour le total sur beaucoup de mains.

</details>

<!-- END GENERATED HEADER -->

## 💡 En une minute

> [!TIP]
> « La [variance](../../docs/GLOSSAIRE.md#variance) s'équilibre sur le [long terme](../../docs/GLOSSAIRE.md#law-of-large-numbers) » confond deux quantités.
> Votre résultat **moyen** par main se stabilise bien vers votre vrai
> [winrate](../../docs/GLOSSAIRE.md#winrate). Mais l'écart entre votre résultat **total** et ce que vous
> « auriez dû » gagner continue de **grandir**, comme la [racine carrée](../../docs/GLOSSAIRE.md#square-root-law) du
> nombre de mains. La chance ne s'équilibre jamais ; un joueur gagnant la
> **dépasse** simplement, parce que son avantage grandit plus vite
> (proportionnellement au nombre de mains).

## 📖 Les mots à connaître

| mot | sens, en termes simples |
| --- | --- |
| **résultat espéré** ([EV](../../docs/GLOSSAIRE.md#expected-value)) | ce que vous gagneriez en moyenne avec votre vrai winrate : ici 2 bb pour 100 mains |
| **résultat total** | les jetons réellement gagnés sur toutes les mains jouées |
| [**écart type**](../../docs/GLOSSAIRE.md#standard-deviation) $\sigma$ | la variation typique sur 100 mains, ici 100 bb |
| **buy-in** | 100 big blinds ; 10 buy-ins = 1 000 bb |
| **$\sqrt n$** | la racine carrée de $n$ : elle grandit, mais de plus en plus lentement (×10 mains → ×3.16 de variation) |

## 🧮 Les maths

Jouez $n$ mains, soit $k = n/100$ blocs de 100, avec un vrai winrate $\mu$
et un écart type $\sigma$ par bloc :

```math
\underbrace{\text{total espéré} = \mu\,k}_{\text{grandit comme } n}
\qquad
\underbrace{\text{écart type du total} = \sigma\sqrt{k}}_{\text{grandit comme } \sqrt n}
\qquad
\underbrace{\text{écart type de la moyenne} = \sigma / \sqrt{k}}_{\text{diminue comme } 1/\sqrt n}
```

Deux conséquences, avec $\Phi$ la fonction de répartition de la loi
normale centrée réduite :

```math
\Pr[\text{au moins } D \text{ sous l'EV}] = \Phi\!\left(-\frac{D}{\sigma\sqrt k}\right) \xrightarrow[k\to\infty]{} \tfrac12,
\qquad
\Pr[\text{perdant au total}] = \Phi\!\left(-\frac{\mu\sqrt k}{\sigma}\right) \xrightarrow[k\to\infty]{} 0 .
```

* La [probabilité](../../docs/GLOSSAIRE.md#probability) d'être 10 buy-ins **sous l'espérance** **augmente**,
  jusqu'à 50 % : la variation finit par dépasser n'importe quel montant
  fixé.
* La probabilité d'être **perdant au total** **diminue**, jusqu'à 0 :
  l'avantage $\mu k$ grandit plus vite que la variation $\sigma\sqrt k$.

<details>
<summary>🔎 Preuve</summary>

Le total est une somme de $k$ blocs [indépendants](../../docs/GLOSSAIRE.md#independence) de moyenne $\mu$ et de
variance $\sigma^2$ : sa moyenne vaut $\mu k$ et sa variance $k\sigma^2$
(les variances de termes indépendants s'additionnent), donc son écart type
vaut $\sigma\sqrt k$. La moyenne est le total divisé par $k$ : écart type
$\sigma/\sqrt k$. D'après le [théorème central limite](../../docs/GLOSSAIRE.md#central-limit-theorem), le total est à peu
près normal, donc

* être au moins $D$ sous sa moyenne a pour probabilité
  $\Phi(-D/(\sigma\sqrt k))$ ; l'argument tend vers 0 et $\Phi(0) = \tfrac12$ ;
* être sous 0 a pour probabilité $\Phi(-\mu k/(\sigma\sqrt k)) = \Phi(-\mu\sqrt k/\sigma)$ ;
  pour $\mu \gt 0$, l'argument tend vers $-\infty$ et $\Phi \to 0$. $\blacksquare$

</details>

## 📊 Les résultats

Vrai winrate 2 bb/100, $\sigma$ = 100 bb/100 :

| mains | écart type du total (bb) | P(≥ 10 buy-ins sous l'EV) | P(perdant au total) |
| --- | --- | --- | --- |
| 10 000 | 1 000 | 15.9 % | $\color{#cf222e}{\textsf{42.1}}$ % |
| 100 000 | 3 162 | 37.6 % | 26.4 % |
| 1 000 000 | 10 000 | 46.0 % | 2.3 % |
| 10 000 000 | 31 623 | $\color{#cf222e}{\textsf{48.7}}$ % | $\color{#1a7f37}{\approx \textsf{0}}$ % |

Le total espéré (ligne du milieu) et la bande qui contient le total 95 %
du temps (lignes extérieures), en big blinds :

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#cf222e, #0969da, #1a7f37"}}}}%%
xychart-beta
    title "Résultat total après n mains (bb) : bande à 95 % autour de l'EV"
    x-axis "mains" ["0", "100k", "250k", "500k", "1M", "2M", "4M"]
    y-axis "bb" -10000 --> 120000
    line [0, -4198, -4800, -3859, 400, 12281, 40800]
    line [0, 2000, 5000, 10000, 20000, 40000, 80000]
    line [0, 8198, 14800, 23859, 39600, 67719, 119200]
```

La bande **s'élargit** (la chance grandit), mais la ligne du milieu monte
plus vite : le bord inférieur ne passe au-dessus de 0 qu'après environ un
million de mains.

```mermaid
flowchart LR
    N["Plus de mains"] --> A["Moyenne par main<br/>→ vrai winrate<br/>(bruit ÷ √n)"]
    N --> T["Total contre EV<br/>l'écart grandit<br/>(bruit × √n)"]
    N --> E["Avantage au total<br/>grandit × n"]
    E & T --> W["Probabilité pour un gagnant<br/>d'être perdant au total → 0"]
    classDef good fill:#dafbe1,stroke:#1a7f37,color:#0d1117
    classDef bad fill:#ffebe9,stroke:#cf222e,color:#0d1117
    class A,E,W good
    class T bad
```

## ⚖️ Verdict

> [!CAUTION]
> **Contre-exemple.** La variance ne disparaît pas : l'écart entre les
> résultats et l'espérance *grandit* avec le volume. Ce qui reste vrai :
> pour un joueur avec un avantage positif, la probabilité d'être perdant
> au total tend vers zéro, parce que l'avantage (∝ n) grandit plus vite
> que le bruit (∝ √n).

## ❓ Questions ouvertes

Les distributions de durée et de profondeur des downswings (cela demande
de simuler des trajectoires, pas seulement des distributions de point
final).

## 🔁 Reproduire

```bash
python examples/variance_long_run.py
python -m pytest tests/test_models.py tests/test_sheet_maths.py
```
