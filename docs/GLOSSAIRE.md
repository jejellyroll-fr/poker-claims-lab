<div align="center">

# 📘 Glossaire · les maths derrière les fiches

**Toutes les notions mathématiques utilisées par les fiches, expliquées une fois, à partir de zéro.**

[🇬🇧 English version](GLOSSARY.md) · [← toutes les fiches](../claims/fr/README.md)

</div>

Chaque fiche relie la **première** mention d'une notion à son entrée ici.
Chaque entrée donne l'idée en mots simples, la formule, un petit exemple
de poker et les notions voisines. Aucune connaissance en maths n'est
supposée au-delà des fractions et des pourcentages.

> [!TIP]
> La première fois, lisez les entrées dans l'ordre : chaque section
> s'appuie sur la précédente. La section 1 (probabilités et espérance)
> suffit pour les fiches EV ; les sections 2 et 3 pour les fiches STAT ; la
> section 4 pour les fiches GTO.

> [!NOTE]
> Les nombres utilisent le point décimal (0.25), comme dans les fiches et
> les scripts qui les produisent.

## 🗺️ Comment les notions s'articulent

```mermaid
flowchart TD
    P["🎲 Probabilité"] --> EV["Espérance (EV)"]
    P --> EQ["Équité"]
    EQ --> EV
    EV --> V["📈 Variance et<br/>écart type"]
    V --> N["Loi normale<br/>théorème central limite"]
    N --> CI["🔬 Erreur type et<br/>intervalle de confiance"]
    CI --> T["Tests : puissance, marge,<br/>non-infériorité"]
    EV --> BR["♟️ Meilleure réponse"]
    BR --> NE["Équilibre de Nash"]
    NE --> EX["Exploitabilité<br/>NashConv"]
    EQ --> ICM["🏆 ICM<br/>(tournois)"]
    classDef p fill:#ddf4ff,stroke:#0969da,color:#0d1117
    classDef s fill:#fff8c5,stroke:#bf8700,color:#0d1117
    classDef g fill:#dafbe1,stroke:#1a7f37,color:#0d1117
    class P,EV,EQ,ICM p
    class V,N,CI,T s
    class BR,NE,EX g
```

## 📑 Sommaire

| section | notions |
| --- | --- |
| 🎲 [1. Probabilités et espérance](#section-probability) | [probabilité](#probability) · [probabilité conditionnelle](#conditional-probability) · [indépendance](#independence) · [espérance](#expected-value) · [range](#range) · [équité](#equity) · [réalisation](#realisation) · [équité refusée](#denied-equity) · [cote du pot](#pot-odds) · [seuil de rentabilité](#break-even) |
| 📈 [2. Variance et long terme](#section-variance) | [variance](#variance) · [écart type](#standard-deviation) · [loi normale](#normal-distribution) · [théorème central limite](#central-limit-theorem) · [loi des grands nombres](#law-of-large-numbers) · [loi de la racine carrée](#square-root-law) · [winrate](#winrate) |
| 🔬 [3. Mesurer à partir de données](#section-data) | [échantillon](#sample) · [erreur type](#standard-error) · [intervalle de confiance](#confidence-interval) · [puissance](#power) · [non-infériorité](#non-inferiority) · [comparaisons multiples](#multiple-comparisons) · [échantillon de test](#hold-out) · [préenregistrement](#pre-registration) · [Monte Carlo](#monte-carlo) · [bootstrap](#bootstrap) · [corrélation](#correlation) · [persistance](#persistence) · [Pareto / 80-20](#pareto) · [courbe de concentration](#concentration-curve) |
| ♟️ [4. Théorie des jeux](#section-game-theory) | [poker de Kuhn](#kuhn-poker) · [ensemble d'information](#information-set) · [somme nulle](#zero-sum) · [stratégie mixte](#mixed-strategy) · [meilleure réponse](#best-response) · [équilibre de Nash](#nash-equilibrium) · [valeur du jeu](#game-value) · [indifférence](#indifference) · [MDF](#mdf) · [exploitabilité](#exploitability) · [NashConv](#nashconv) · [regret et CFR](#regret) · [abstraction](#abstraction) · [node lock](#node-locking) |
| 🏆 [5. Tournois](#section-tournaments) | [ICM](#icm) · [modèle de Harville](#harville) |

---

<a id="section-probability"></a>
## 🎲 1. Probabilités et espérance

<a id="probability"></a>
### Probabilité

Un nombre entre 0 et 1 (ou 0 % et 100 %) qui dit à quelle fréquence un
événement se produit sur le long terme : 0 jamais, 1 toujours. Quand toutes
les issues sont également probables, c'est un comptage :

```math
\Pr[A] = \frac{\text{nombre d'issues où } A \text{ se produit}}{\text{nombre total d'issues}} .
```

**Exemple au poker.** Il y a 1 326 mains de départ à deux cartes, dont 78
paires servies (13 rangs × 6 façons), donc
$\Pr[\text{paire}] = 78/1326 \approx 5.9$ %.

Trois règles couvrent l'essentiel des fiches :

* **complémentaire** : $\Pr[\text{non } A] = 1 - \Pr[A]$ ;
* **ou**, pour des événements qui ne peuvent pas arriver ensemble : on
  additionne les probabilités ;
* **et**, pour des événements [indépendants](#independence) : on les
  multiplie.

<a id="conditional-probability"></a>
### Probabilité conditionnelle

La probabilité de $A$ **sachant** que $B$ s'est produit, notée
$\Pr[A \mid B]$ (« A sachant B ») :

```math
\Pr[A \mid B] = \frac{\Pr[A \text{ et } B]}{\Pr[B]} .
```

**Exemple au poker** (EXP-001). Au poker de Kuhn, le premier joueur mise
un valet avec probabilité $\alpha$ et un roi avec probabilité $3\alpha$.
Sachant qu'il a misé, la probabilité qu'il ait un valet vaut
$\alpha / (\alpha + 3\alpha) = 1/4$ : un bluff pour trois value bets. Lire
une mise, c'est toujours calculer une probabilité conditionnelle.

<a id="independence"></a>
### Indépendance

Deux événements sont **indépendants** quand connaître l'un ne dit rien sur
l'autre : $\Pr[A \text{ et } B] = \Pr[A] \cdot \Pr[B]$. Les mains
successives d'une table sont presque indépendantes, c'est pourquoi leurs
[variances](#variance) s'additionnent.

> [!WARNING]
> Les décisions prises sur le même board, dans la même main ou la même
> session ne sont souvent **pas** indépendantes. Les traiter comme
> indépendantes rend les [intervalles de confiance](#confidence-interval)
> trop étroits (HEUR-001, STAT-004) ; le [bootstrap par grappes](#bootstrap)
> et les [erreurs types](#standard-error) par grappe corrigent cela.

<a id="expected-value"></a>
### Espérance (EV)

Le résultat moyen d'une décision si on pouvait la répéter de nombreuses
fois : chaque résultat possible $x_i$ pondéré par sa
[probabilité](#probability) $p_i$.

```math
\text{EV} = \sum_i p_i \, x_i = p_1 x_1 + p_2 x_2 + \dots
```

**Exemple au poker.** Le pot vaut 20 et l'adversaire mise 10. Vous payez 10
pour gagner 30 (le pot plus la mise) et vous gagnez 25 % du temps :

```math
\text{EV(call)} = 0.25 \times (+30) + 0.75 \times (-10) = 7.5 - 7.5 = 0 .
```

```mermaid
flowchart LR
    C(["Payer 10"]) -->|"25 %"| W["+30"]
    C -->|"75 %"| L["−10"]
    W & L --> E["EV = 0.25 × 30 − 0.75 × 10 = 0"]
    classDef good fill:#dafbe1,stroke:#1a7f37,color:#0d1117
    classDef bad fill:#ffebe9,stroke:#cf222e,color:#0d1117
    classDef info fill:#ddf4ff,stroke:#0969da,color:#0d1117
    class W good
    class L bad
    class E info
```

Une décision se juge à la **différence** d'EV entre les options qu'on a
réellement (miser *ou* checker, payer *ou* se coucher), pas à son EV seule :
voir EV-001 et EV-003. L'EV ne dit rien de l'ampleur des variations autour
d'elle : c'est le rôle de la [variance](#variance).

<a id="range"></a>
### Range

Toutes les mains qu'un joueur peut avoir dans un spot donné, chacune avec
sa [probabilité](#probability). Mathématiquement, une range est une loi de
probabilité sur les mains : ses poids font 1 au total. « La moitié de
meilleures mains, la moitié de rien » est une range à deux groupes de poids
0.5 chacun.

<a id="equity"></a>
### Équité

La part du pot qu'une main gagnerait si toutes les cartes restantes étaient
distribuées sans autre mise ; une égalité compte pour une demi-victoire :

```math
e = \Pr[\text{gagner}] + \tfrac12 \Pr[\text{égalité}] .
```

Contre une [range](#range), c'est la moyenne sur les mains adverses,
pondérée par leurs probabilités. **Exemple** (EQ-001) : sur un flop
Ts 9d 2c, QsJh a 43.5 % d'équité contre 8c8d. L'équité se calcule en
listant tous les boards possibles (énumération exacte) ou en distribuant
beaucoup de boards au hasard ([Monte Carlo](#monte-carlo)).

L'équité n'est **pas** ce que rapporte une main une fois les mises en
jeu : voir la [réalisation](#realisation).

<a id="realisation"></a>
### Réalisation de l'équité

Ce qu'une main rapporte réellement, divisé par ce que promet son
[équité](#equity) brute dans un pot de taille $P$ :

```math
R = \frac{\text{EV}}{e \cdot P} .
```

$R = 1$ : la main rapporte exactement son équité. $R \lt 1$ : elle
sous-réalise (elle se couche trop souvent ou se fait bluffer). $R \gt 1$ :
elle sur-réalise (elle gagne de plus gros pots quand elle touche). EQ-001
porte sur cet écart.

<a id="denied-equity"></a>
### Équité refusée (fold equity)

Quand un adversaire se couche, il abandonne l'[équité](#equity) de sa
main ; vous gagnez tout le pot au lieu de votre part. Avec une fraction $f$
de mains qui se couchent et votre équité $e_F$ contre elles :

```math
\text{équité refusée} = f \cdot P \,(1 - e_F) .
```

Si les mains qui se couchent n'avaient aucune chance ($e_F = 1$), rien
n'est refusé : elles auraient perdu de toute façon (EV-001, EV-002).

<a id="pot-odds"></a>
### Cote du pot

Le **prix** d'un call : ce que vous mettez par rapport au pot que vous
pouvez gagner. Face à une mise $B$ dans un pot $P$, payer est justifié par
l'[équité](#equity) seule quand

```math
e \;\ge\; \frac{B}{P + 2B} \qquad \text{(votre call divisé par le pot final)} .
```

**Exemple.** Pot 10, mise 20 : il faut $20 / 50 = 40$ % d'équité. La cote
du pot dit à **celui qui paie** s'il doit payer ; elle ne dit pas à celui
qui mise si sa mise était bonne (EV-001).

<a id="break-even"></a>
### Seuil de rentabilité

La valeur d'une [probabilité](#probability) pour laquelle deux options ont
la même [EV](#expected-value). Si payer donne $W$ quand vous gagnez et $L$
quand vous perdez, et que se coucher garde $F$ :

```math
p \cdot W + (1 - p) \cdot L = F
\quad\Longleftrightarrow\quad
p^{\ast} = \frac{F - L}{W - L} .
```

Au-dessus de $p^{\ast}$ on paie, en dessous on se couche. La
[cote du pot](#pot-odds) en est le cas particulier du cash game ;
l'[ICM](#icm) change $W$, $L$ et $F$ en tournoi (ICM-001 : 60.7 % au lieu
de 50 %).

---

<a id="section-variance"></a>
## 📈 2. Variance et long terme

<a id="variance"></a>
### Variance

À quelle distance de leur [espérance](#expected-value) les résultats
tombent typiquement, mesurée comme la moyenne de l'écart **au carré** :

```math
\mathrm{Var}(X) = \mathbb E\bigl[(X - \mu)^2\bigr], \qquad \mu = \mathbb E[X] .
```

Pour des résultats [indépendants](#independence), les variances
**s'additionnent** :
$\mathrm{Var}(X + Y) = \mathrm{Var}(X) + \mathrm{Var}(Y)$.
Cette règle simple porte toute la section 2. Son unité est au carré (bb²),
donc en pratique on lit sa racine carrée, l'[écart type](#standard-deviation).

<a id="standard-deviation"></a>
### Écart type

La racine carrée de la [variance](#variance),
$\sigma = \sqrt{\mathrm{Var}}$, dans la même unité que les résultats.
C'est la taille typique d'une variation. En no-limit hold'em, un écart type
d'environ **100 bb pour 100 mains** est un ordre de grandeur courant (les
fiches STAT utilisent cette valeur).

<a id="normal-distribution"></a>
### Loi normale

La courbe en cloche. Un résultat normal de moyenne $\mu$ et d'écart type
$\sigma$ tombe

| à cette distance de la moyenne | à cette fréquence |
| --- | --- |
| ± 1 σ | 68 % |
| ± 1.96 σ | **95 %** (l'intervalle habituel) |
| ± 3 σ | 99.7 % |

$\Phi(z)$ est la probabilité qu'une loi normale centrée réduite (moyenne
0, écart type 1) soit sous $z$ ; $\varphi$ est sa densité, la hauteur de la
cloche. Le [théorème central limite](#central-limit-theorem) explique
pourquoi les totaux au poker sont presque normaux.

<a id="central-limit-theorem"></a>
### Théorème central limite

La somme (ou la moyenne) de beaucoup de résultats
[indépendants](#independence) suit **à peu près une loi normale**, quelle
que soit la loi d'un seul résultat. Une main de poker est loin d'une cloche
(surtout de petites pertes, quelques gros pots), mais le total sur des
milliers de mains en est proche. C'est ce qui permet à STAT-002 et STAT-003
d'utiliser les formules de la [loi normale](#normal-distribution).

<a id="law-of-large-numbers"></a>
### Loi des grands nombres

Le résultat **moyen** par main se rapproche de plus en plus de
l'[espérance](#expected-value) quand le nombre de mains augmente. On la
comprend souvent de travers comme « la chance s'équilibre » : la moyenne se
stabilise, mais l'écart entre le **total** et son espérance continue de
grandir, comme $\sqrt n$ (voir la [loi de la racine carrée](#square-root-law)
et STAT-003).

<a id="square-root-law"></a>
### Loi de la racine carrée

Pour $n$ blocs [indépendants](#independence), chacun d'écart type
$\sigma$ :

```math
\underbrace{\text{écart type du total} = \sigma\sqrt n}_{\text{grandit}}
\qquad\qquad
\underbrace{\text{écart type de la moyenne} = \sigma / \sqrt n}_{\text{diminue}}
```

Quatre fois plus de mains donnent **deux fois** plus de précision, pas
quatre. Avec $\sigma$ = 100 bb/100 :

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#cf222e, #0969da"}}}}%%
xychart-beta
    title "Variation par rapport à 10 000 mains : total (rouge) et winrate (bleu)"
    x-axis "mains" ["10k", "40k", "90k", "160k", "250k"]
    y-axis "× la variation à 10k mains" 0 --> 5
    line [1, 2, 3, 4, 5]
    line [1, 0.5, 0.33, 0.25, 0.2]
```

À 10 000 mains, le total varie d'environ 1 000 bb et le winrate d'environ
10 bb/100 ; à 250 000 mains, de 5 000 bb et 2 bb/100 : le total varie de
plus en plus pendant que le winrate se stabilise.

<a id="winrate"></a>
### Winrate (bb/100)

Le résultat moyen en big blinds pour 100 mains. Le **vrai** winrate est
l'[espérance](#expected-value) de la stratégie d'un joueur ; le winrate
**observé** est le vrai plus la chance. Les distinguer demande un
[intervalle de confiance](#confidence-interval) et, en général, un très
grand [échantillon](#sample) (STAT-002).

---

<a id="section-data"></a>
## 🔬 3. Mesurer à partir de données

<a id="sample"></a>
### Échantillon et taille d'échantillon

Les données réellement observées : mains, décisions, sessions ou joueurs.
Leur nombre $n$ fixe la précision via la
[loi de la racine carrée](#square-root-law). Un échantillon est un tirage
parmi beaucoup d'autres possibles : un autre mois de jeu donnerait d'autres
nombres.

<a id="standard-error"></a>
### Erreur type

L'[écart type](#standard-deviation) d'une **estimation** (une moyenne, une
part, une différence), c'est-à-dire de combien elle bougerait d'un
[échantillon](#sample) à l'autre. Pour une moyenne de $n$ valeurs
indépendantes :

```math
\text{SE} = \frac{\sigma}{\sqrt n} .
```

Pour une équité estimée avec $N$ boards tirés au hasard,
$\text{SE} = \sqrt{e(1 - e)/N}$ (EQ-001).

<a id="confidence-interval"></a>
### Intervalle de confiance

Un intervalle construit à partir des données pour contenir la vraie valeur
dans 95 % des échantillons :

```math
\text{estimation} \;\pm\; 1.96 \times \text{SE} .
```

**Exemple** (STAT-002) : 5 bb/100 sur 50 000 mains avec $\sigma$ = 100
donne $5 \pm 8.8$, soit de −3.8 à +13.8. L'intervalle contient 0 : les
données ne permettent pas d'exclure un joueur perdant. Une **borne
unilatérale** ne garde qu'un côté (la borne supérieure avec
$1.645 \times \text{SE}$ à 95 %).

<a id="power"></a>
### Puissance statistique

La probabilité qu'une étude conclue correctement quand l'effet qu'elle
cherche existe vraiment. Une petite étude a une faible puissance : elle
finit souvent « non concluante » ou, avec un test mal choisi, à tort « pas
de différence ». La puissance se calcule **avant** de collecter les données
(HEUR-001).

<a id="non-inferiority"></a>
### Test de non-infériorité et marge

« Pas significativement pire » ne veut **pas** dire « aussi bon » : une
petite étude ne trouve presque jamais de différence significative. Un test
de non-infériorité fixe à l'avance une **marge** $\delta$, la plus grande
différence sans importance, et ne conclut que si la
[borne de confiance](#confidence-interval) supérieure de la différence
reste en dessous :

```math
\hat D + z \cdot \text{SE}(\hat D) \;\lt\; \delta .
```

```mermaid
flowchart LR
    I{"Où se trouve<br/>l'intervalle de confiance ?"} -->|"entièrement sous δ"| OK["✅ dans la marge"]
    I -->|"entièrement au-dessus de δ"| F["❌ pire que la marge"]
    I -->|"chevauche δ"| U["⚠️ non concluant"]
    classDef good fill:#dafbe1,stroke:#1a7f37,color:#0d1117
    classDef bad fill:#ffebe9,stroke:#cf222e,color:#0d1117
    classDef warn fill:#fff8c5,stroke:#bf8700,color:#0d1117
    class OK good
    class F bad
    class U warn
```

<a id="multiple-comparisons"></a>
### Comparaisons multiples (Bonferroni)

Testez 20 choses au seuil de 5 % et, en moyenne, l'une sortira
« significative » par pur hasard. La correction de Bonferroni teste chacune
de $k$ hypothèses au seuil $\alpha / k$ au lieu de $\alpha$.

<a id="hold-out"></a>
### Échantillon de test

Des données mises de côté et utilisées **une seule fois**, pour le test
final, après que tout le reste (la règle, ses réglages) a été choisi sur
des données de développement séparées. Une règle jugée sur les données qui
l'ont construite paraît meilleure qu'elle ne l'est.

<a id="pre-registration"></a>
### Préenregistrement

Écrire, **avant** de voir les données, l'hypothèse, la mesure, les seuils
(marge, bande, α), le découpage de l'échantillon et l'analyse. Cela empêche
« essayer jusqu'à ce que ça marche » de passer pour un résultat. Modèle :
[PREREGISTRATION_TEMPLATE.md](PREREGISTRATION_TEMPLATE.md) (en anglais).

<a id="monte-carlo"></a>
### Simulation de Monte Carlo

Estimer un nombre en simulant un processus aléatoire de nombreuses fois et
en faisant la moyenne. L'erreur diminue comme $1/\sqrt N$ avec le nombre
$N$ de simulations ([loi de la racine carrée](#square-root-law)), et fixer
la **graine** aléatoire rend le résultat reproductible.

<a id="bootstrap"></a>
### Bootstrap

Estimer l'incertitude d'un nombre en le recalculant sur beaucoup de faux
échantillons tirés **avec remise** dans le vrai. Un **bootstrap par
grappes** rééchantillonne des groupes entiers (sessions, boards) plutôt
que des décisions isolées, pour respecter la corrélation à l'intérieur de
chaque groupe (STAT-004).

<a id="correlation"></a>
### Corrélation

Un nombre $r$ entre −1 et 1 qui mesure à quel point deux quantités varient
ensemble : 1 = parfaitement ensemble, 0 = aucun lien linéaire, −1 =
parfaitement opposées. Corrélation n'est pas causalité, et $r = 0$ ne veut
pas dire « aucun lien », seulement aucun lien en ligne droite.

<a id="persistence"></a>
### Persistance

La [corrélation](#correlation) entre les résultats des mêmes joueurs sur
deux périodes séparées. Si les résultats valent le vrai talent $T$ plus un
bruit indépendant $N$ :

```math
r = \frac{\mathrm{Var}(T)}{\mathrm{Var}(T) + \mathrm{Var}(N)} .
```

Sans talent, $r = 0$ ; un $r$ nettement positif est un signe de talent
(STAT-001).

<a id="pareto"></a>
### Principe de Pareto (80/20)

L'idée qu'une petite part des unités (joueurs, spots) porte l'essentiel
d'un total. C'est une **forme à mesurer**, pas une loi : avec de la pure
chance, les 20 % de joueurs du haut prennent déjà environ 70 % des profits,
$e^{-z^2/2} \approx 0.70$ avec $z \approx 0.84$ (STAT-001).

<a id="concentration-curve"></a>
### Courbe de concentration

On classe les unités de la plus grande à la plus petite et on trace la
part cumulée du total portée par la fraction $x$ du haut :

```math
C(x) = \frac{\text{somme des } x \cdot n \text{ plus grandes valeurs}}{\text{somme des } n \text{ valeurs}} .
```

$C(x) = x$ quand toutes les unités sont égales ; « 80/20 » signifie
$C(0.2) \approx 0.8$. La courbe dépend du regroupement des unités, et des
estimations bruitées la gonflent (STAT-004, STAT-005).

---

<a id="section-game-theory"></a>
## ♟️ 4. Théorie des jeux

<a id="kuhn-poker"></a>
### Poker de Kuhn

Le plus petit jeu de poker avec du bluff (Kuhn, 1950) : trois cartes
(J < Q < K), une carte chacun, une ante de 1, une seule taille de mise de
1. Il est assez petit pour tout calculer exactement, ce qui en fait le
laboratoire des fiches GTO.

<a id="information-set"></a>
### Ensemble d'information

Un point de décision **tel que le joueur le voit** : ses propres cartes et
les actions passées, mais pas les cartes adverses. Une stratégie choisit
une fréquence d'action par ensemble d'information. Le poker de Kuhn en a 12.

<a id="zero-sum"></a>
### Jeu à somme nulle

Ce qu'un joueur gagne, les autres le perdent : les gains font toujours 0
au total. Le poker en tête-à-tête sans rake est à somme nulle ; un **rake**
casse cela (la maison prend une part), comme les arrangements entre
joueurs. Les résultats les plus forts de la théorie des jeux (la
[valeur du jeu](#game-value)) ne valent que pour les jeux à deux joueurs
et à somme nulle.

<a id="mixed-strategy"></a>
### Stratégies mixtes et pures

Une stratégie **pure** prend toujours la même action dans un spot. Une
stratégie **mixte** tire au sort : payer 1/3, se coucher 2/3. Mélanger
n'est pas de l'indécision : cela garde l'adversaire
[indifférent](#indifference), qui ne peut donc pas exploiter un choix
prévisible (GTO-003).

<a id="best-response"></a>
### Meilleure réponse

La stratégie la plus rentable face à **une** stratégie adverse fixée. C'est
le jeu « exploitant » : maximal contre cet adversaire, mais parfois très
mauvais contre un autre.

<a id="nash-equilibrium"></a>
### Équilibre de Nash (GTO)

Un ensemble de stratégies, une par joueur, où chacune est une
[meilleure réponse](#best-response) aux autres : personne ne gagne à
changer **seulement sa propre** stratégie (Nash, 1951). Dans le langage du
poker, jouer « GTO » veut dire jouer une stratégie d'équilibre.

```mermaid
flowchart LR
    S1["Stratégie de J1"] -->|"meilleure réponse à"| S2["Stratégie de J2"]
    S2 -->|"meilleure réponse à"| S1
    S1 & S2 --> E["Équilibre :<br/>aucun joueur ne gagne<br/>à changer seul"]
    classDef good fill:#dafbe1,stroke:#1a7f37,color:#0d1117
    classDef info fill:#ddf4ff,stroke:#0969da,color:#0d1117
    class S1,S2 info
    class E good
```

Un jeu peut avoir **beaucoup** d'équilibres (EXP-001), et à trois joueurs
ou plus, un équilibre ne garantit rien face à des joueurs qui changent
ensemble (GTO-002).

<a id="game-value"></a>
### Valeur du jeu et minimax

Dans un jeu à deux joueurs et à [somme nulle](#zero-sum), le **théorème du
minimax** (von Neumann, 1928) dit qu'il existe un nombre $v$ tel que le
joueur 1 peut s'assurer de gagner au moins $v$ et le joueur 2 peut
s'assurer que le joueur 1 gagne au plus $v$ :

```math
\max_{s_1} \min_{s_2} u(s_1, s_2) = v = \min_{s_2} \max_{s_1} u(s_1, s_2) .
```

Les stratégies d'[équilibre](#nash-equilibrium) sont exactement ces
garanties. Au poker de Kuhn, $v = -1/18$ pour le premier joueur.

<a id="indifference"></a>
### Indifférence

Un joueur est indifférent entre deux actions quand elles ont exactement la
même [EV](#expected-value) ; tout mélange des deux est alors aussi bon. À
l'équilibre, un joueur qui mélange est indifférent, et ce sont les
fréquences de l'adversaire qui le rendent indifférent. C'est ainsi qu'on
calcule les fréquences d'équilibre à la main (EXP-001, GTO-003).

<a id="mdf"></a>
### Fréquence minimale de défense (MDF)

Face à une mise $B$ dans un pot $P$, la part de mains avec laquelle le
défenseur doit continuer pour qu'un pur bluff ne rapporte rien :

```math
\text{MDF} = \frac{P}{P + B} .
```

Mise pot : 1/2 ; mise de deux fois le pot : 1/3. C'est une propriété de
l'équilibre d'un jeu simple, pas une règle à suivre face à tout adversaire
(GTO-002).

<a id="exploitability"></a>
### Exploitabilité

Ce qu'une stratégie perd face à un adversaire qui la connaît et joue la
[meilleure réponse](#best-response), par rapport à la
[valeur du jeu](#game-value). Nulle exactement pour une stratégie
d'équilibre. Dans ce dépôt, exploitabilité = [NashConv](#nashconv) / 2.

<a id="nashconv"></a>
### NashConv

La distance d'une paire de stratégies à l'équilibre : ce que le joueur 1
gagnerait en passant à une meilleure réponse, plus ce que gagnerait le
joueur 2.

```math
\text{NashConv} = \bigl(\text{gain MR de J1}\bigr) + \bigl(\text{gain MR de J2}\bigr) \ge 0 .
```

Un équilibre approché de NashConv $\varepsilon$ garantit encore au moins
$v - \varepsilon$ (GTO-002). Les outils diffèrent d'un facteur 2 dans ce
qu'ils appellent « exploitabilité » : vérifiez toujours la convention.

<a id="regret"></a>
### Regret et CFR

Le **regret** d'une action est ce qu'on aurait gagné de plus en la prenant
toujours. **CFR** (minimisation du regret contrefactuel, Zinkevich et al.,
2007) fait jouer un jeu contre lui-même de nombreuses fois, en déplaçant la
fréquence vers les actions à regret positif. Dans les jeux à deux joueurs
et à somme nulle, la stratégie **moyenne** converge vers un équilibre ; son
[NashConv](#nashconv) mesure à quel point elle en est proche.

<a id="abstraction"></a>
### Abstraction

Le jeu simplifié qu'un solveur résout vraiment : moins de tailles de mise,
des ranges fixées, un arbre élagué. Les garanties d'un solveur valent dans
le jeu abstrait ; les transposer au vrai jeu demande une preuve ou une
mesure (GTO-002 : un équilibre exact du jeu abstrait surestime son vrai
pire cas de 1/8 de pot).

<a id="node-locking"></a>
### Node lock

Fixer la stratégie de l'adversaire à un endroit selon une **estimation**,
puis calculer la [meilleure réponse](#best-response). Cela change une
hypothèse ; cela n'ajoute aucune information. Si l'estimation est fausse,
la réponse verrouillée peut perdre plus que l'équilibre (GTO-002).

---

<a id="section-tournaments"></a>
## 🏆 5. Tournois

<a id="icm"></a>
### ICM (Independent Chip Model)

Transforme les tapis d'un tournoi en gains espérés, en utilisant le
[modèle de Harville](#harville) pour les probabilités de classement :

```math
\text{ICM}_i = \sum_k \text{paiement}_k \cdot \Pr[i \text{ finit } k\text{-ième}] .
```

Les jetons ne sont pas de l'argent : doubler un tapis ne double pas son
gain, donc payer un all-in demande plus d'[équité](#equity) qu'en cash
game (ICM-001).

<a id="harville"></a>
### Modèle de Harville

La règle derrière l'ICM (Harville, 1973) : la probabilité de finir premier
est la part des jetons, $s_i / S$ ; la deuxième place est ensuite tirée de
la même façon parmi les joueurs restants, et ainsi de suite. Il ignore le
niveau de jeu, la position et les blindes : c'est un modèle, pas la vraie
valeur d'un tapis.

---

## 📍 Où chaque notion est utilisée

Les fiches qui renvoient à chaque entrée. Ce tableau est reconstruit par
`poker_claims_lab render`.
`python -m poker_claims_lab render` exécute le même code lorsque le dossier de
scripts de l'environnement n'est pas dans le `PATH`.

<!-- BEGIN GENERATED USAGE -->
| notion | fiches |
| --- | --- |
| [Probabilité](#probability) | [EQ-001](../claims/fr/EQ-001.md) · [EV-001](../claims/fr/EV-001.md) · [EXP-001](../claims/fr/EXP-001.md) · [EXP-002](../claims/fr/EXP-002.md) · [GTO-002](../claims/fr/GTO-002.md) · [GTO-003](../claims/fr/GTO-003.md) · [HEUR-001](../claims/fr/HEUR-001.md) · [ICM-001](../claims/fr/ICM-001.md) · [STAT-003](../claims/fr/STAT-003.md) |
| [Probabilité conditionnelle](#conditional-probability) | — |
| [Indépendance](#independence) | [EQ-001](../claims/fr/EQ-001.md) · [EXP-002](../claims/fr/EXP-002.md) · [HEUR-001](../claims/fr/HEUR-001.md) · [STAT-001](../claims/fr/STAT-001.md) · [STAT-002](../claims/fr/STAT-002.md) · [STAT-003](../claims/fr/STAT-003.md) · [STAT-004](../claims/fr/STAT-004.md) · [STAT-005](../claims/fr/STAT-005.md) |
| [Espérance (EV)](#expected-value) | [EV-001](../claims/fr/EV-001.md) · [EV-002](../claims/fr/EV-002.md) · [EV-003](../claims/fr/EV-003.md) · [EXP-001](../claims/fr/EXP-001.md) · [EXP-002](../claims/fr/EXP-002.md) · [GTO-002](../claims/fr/GTO-002.md) · [GTO-003](../claims/fr/GTO-003.md) · [HEUR-001](../claims/fr/HEUR-001.md) · [STAT-003](../claims/fr/STAT-003.md) · [STAT-004](../claims/fr/STAT-004.md) · [STAT-005](../claims/fr/STAT-005.md) |
| [Range](#range) | [EV-001](../claims/fr/EV-001.md) · [EV-002](../claims/fr/EV-002.md) · [EV-003](../claims/fr/EV-003.md) · [GTO-002](../claims/fr/GTO-002.md) |
| [Équité](#equity) | [EQ-001](../claims/fr/EQ-001.md) · [EV-001](../claims/fr/EV-001.md) · [EV-002](../claims/fr/EV-002.md) · [EV-003](../claims/fr/EV-003.md) · [ICM-001](../claims/fr/ICM-001.md) |
| [Réalisation de l'équité](#realisation) | [EQ-001](../claims/fr/EQ-001.md) · [EV-003](../claims/fr/EV-003.md) |
| [Équité refusée (fold equity)](#denied-equity) | [EV-002](../claims/fr/EV-002.md) |
| [Cote du pot](#pot-odds) | [EV-001](../claims/fr/EV-001.md) |
| [Seuil de rentabilité](#break-even) | [ICM-001](../claims/fr/ICM-001.md) |
| [Variance](#variance) | [EQ-001](../claims/fr/EQ-001.md) · [STAT-001](../claims/fr/STAT-001.md) · [STAT-002](../claims/fr/STAT-002.md) · [STAT-003](../claims/fr/STAT-003.md) · [STAT-004](../claims/fr/STAT-004.md) |
| [Écart type](#standard-deviation) | [STAT-001](../claims/fr/STAT-001.md) · [STAT-002](../claims/fr/STAT-002.md) · [STAT-003](../claims/fr/STAT-003.md) |
| [Loi normale](#normal-distribution) | [HEUR-001](../claims/fr/HEUR-001.md) · [STAT-001](../claims/fr/STAT-001.md) |
| [Théorème central limite](#central-limit-theorem) | [STAT-002](../claims/fr/STAT-002.md) · [STAT-003](../claims/fr/STAT-003.md) |
| [Loi des grands nombres](#law-of-large-numbers) | [STAT-003](../claims/fr/STAT-003.md) |
| [Loi de la racine carrée](#square-root-law) | [EQ-001](../claims/fr/EQ-001.md) · [STAT-003](../claims/fr/STAT-003.md) |
| [Winrate (bb/100)](#winrate) | [COMPLEX-001](../claims/fr/COMPLEX-001.md) · [STAT-001](../claims/fr/STAT-001.md) · [STAT-002](../claims/fr/STAT-002.md) · [STAT-003](../claims/fr/STAT-003.md) · [STAT-004](../claims/fr/STAT-004.md) · [STAT-005](../claims/fr/STAT-005.md) |
| [Échantillon et taille d'échantillon](#sample) | [EXP-002](../claims/fr/EXP-002.md) · [HEUR-001](../claims/fr/HEUR-001.md) · [STAT-002](../claims/fr/STAT-002.md) · [STAT-004](../claims/fr/STAT-004.md) · [STAT-005](../claims/fr/STAT-005.md) |
| [Erreur type](#standard-error) | [EQ-001](../claims/fr/EQ-001.md) · [HEUR-001](../claims/fr/HEUR-001.md) · [STAT-002](../claims/fr/STAT-002.md) · [STAT-005](../claims/fr/STAT-005.md) |
| [Intervalle de confiance](#confidence-interval) | [EQ-001](../claims/fr/EQ-001.md) · [HEUR-001](../claims/fr/HEUR-001.md) · [STAT-002](../claims/fr/STAT-002.md) |
| [Puissance statistique](#power) | [HEUR-001](../claims/fr/HEUR-001.md) |
| [Test de non-infériorité et marge](#non-inferiority) | [HEUR-001](../claims/fr/HEUR-001.md) |
| [Comparaisons multiples (Bonferroni)](#multiple-comparisons) | [HEUR-001](../claims/fr/HEUR-001.md) |
| [Échantillon de test](#hold-out) | [HEUR-001](../claims/fr/HEUR-001.md) · [STAT-004](../claims/fr/STAT-004.md) · [STAT-005](../claims/fr/STAT-005.md) |
| [Préenregistrement](#pre-registration) | [HEUR-001](../claims/fr/HEUR-001.md) · [STAT-004](../claims/fr/STAT-004.md) · [STAT-005](../claims/fr/STAT-005.md) |
| [Simulation de Monte Carlo](#monte-carlo) | [EQ-001](../claims/fr/EQ-001.md) |
| [Bootstrap](#bootstrap) | [STAT-004](../claims/fr/STAT-004.md) |
| [Corrélation](#correlation) | [HEUR-001](../claims/fr/HEUR-001.md) · [STAT-001](../claims/fr/STAT-001.md) · [STAT-004](../claims/fr/STAT-004.md) · [STAT-005](../claims/fr/STAT-005.md) |
| [Persistance](#persistence) | [STAT-001](../claims/fr/STAT-001.md) |
| [Principe de Pareto (80/20)](#pareto) | [STAT-001](../claims/fr/STAT-001.md) · [STAT-004](../claims/fr/STAT-004.md) · [STAT-005](../claims/fr/STAT-005.md) |
| [Courbe de concentration](#concentration-curve) | [STAT-005](../claims/fr/STAT-005.md) |
| [Poker de Kuhn](#kuhn-poker) | [COMPLEX-001](../claims/fr/COMPLEX-001.md) · [EXP-001](../claims/fr/EXP-001.md) · [GTO-001](../claims/fr/GTO-001.md) · [GTO-003](../claims/fr/GTO-003.md) |
| [Ensemble d'information](#information-set) | [COMPLEX-001](../claims/fr/COMPLEX-001.md) · [GTO-003](../claims/fr/GTO-003.md) |
| [Jeu à somme nulle](#zero-sum) | [COMPLEX-001](../claims/fr/COMPLEX-001.md) · [GTO-001](../claims/fr/GTO-001.md) · [GTO-002](../claims/fr/GTO-002.md) |
| [Stratégies mixtes et pures](#mixed-strategy) | [GTO-003](../claims/fr/GTO-003.md) |
| [Meilleure réponse](#best-response) | [COMPLEX-001](../claims/fr/COMPLEX-001.md) · [EXP-001](../claims/fr/EXP-001.md) · [EXP-002](../claims/fr/EXP-002.md) · [GTO-001](../claims/fr/GTO-001.md) · [GTO-002](../claims/fr/GTO-002.md) · [GTO-003](../claims/fr/GTO-003.md) · [HEUR-001](../claims/fr/HEUR-001.md) |
| [Équilibre de Nash (GTO)](#nash-equilibrium) | [COMPLEX-001](../claims/fr/COMPLEX-001.md) · [EXP-001](../claims/fr/EXP-001.md) · [EXP-002](../claims/fr/EXP-002.md) · [GTO-001](../claims/fr/GTO-001.md) · [GTO-002](../claims/fr/GTO-002.md) · [GTO-003](../claims/fr/GTO-003.md) · [HEUR-001](../claims/fr/HEUR-001.md) |
| [Valeur du jeu et minimax](#game-value) | [COMPLEX-001](../claims/fr/COMPLEX-001.md) · [EXP-001](../claims/fr/EXP-001.md) · [GTO-001](../claims/fr/GTO-001.md) · [GTO-002](../claims/fr/GTO-002.md) · [GTO-003](../claims/fr/GTO-003.md) |
| [Indifférence](#indifference) | [EXP-001](../claims/fr/EXP-001.md) · [EXP-002](../claims/fr/EXP-002.md) · [GTO-002](../claims/fr/GTO-002.md) · [GTO-003](../claims/fr/GTO-003.md) |
| [Fréquence minimale de défense (MDF)](#mdf) | [GTO-002](../claims/fr/GTO-002.md) |
| [Exploitabilité](#exploitability) | [EXP-001](../claims/fr/EXP-001.md) · [GTO-001](../claims/fr/GTO-001.md) · [GTO-002](../claims/fr/GTO-002.md) · [GTO-003](../claims/fr/GTO-003.md) |
| [NashConv](#nashconv) | [GTO-002](../claims/fr/GTO-002.md) |
| [Regret et CFR](#regret) | [EQ-001](../claims/fr/EQ-001.md) · [GTO-002](../claims/fr/GTO-002.md) · [HEUR-001](../claims/fr/HEUR-001.md) |
| [Abstraction](#abstraction) | [GTO-002](../claims/fr/GTO-002.md) |
| [Node lock](#node-locking) | [GTO-002](../claims/fr/GTO-002.md) |
| [ICM (Independent Chip Model)](#icm) | [ICM-001](../claims/fr/ICM-001.md) |
| [Modèle de Harville](#harville) | [ICM-001](../claims/fr/ICM-001.md) |
<!-- END GENERATED USAGE -->
