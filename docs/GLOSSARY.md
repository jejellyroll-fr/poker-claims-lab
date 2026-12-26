<div align="center">

# 📘 Glossary · the maths behind the claims

**Every mathematical notion the claim sheets use, explained once, from scratch.**

[🇫🇷 Version française](GLOSSAIRE.md) · [← all claims](../README.md#the-corpus)

</div>

Each claim sheet links the **first** time it mentions a notion to its entry
here. Every entry gives the idea in plain words, the formula, a small poker
example, and the related notions. No prior maths is assumed beyond
fractions and percentages.

> [!TIP]
> Read the entries in order the first time: each section builds on the one
> before. Section 1 (probability and expected value) is enough for the EV
> sheets; sections 2 and 3 for the STAT sheets; section 4 for the GTO sheets.

## 🗺️ How the notions fit together

```mermaid
flowchart TD
    P["🎲 Probability"] --> EV["Expected value (EV)"]
    P --> EQ["Equity"]
    EQ --> EV
    EV --> V["📈 Variance and<br/>standard deviation"]
    V --> N["Normal distribution<br/>central limit theorem"]
    N --> CI["🔬 Standard error and<br/>confidence interval"]
    CI --> T["Tests: power, margin,<br/>non-inferiority"]
    EV --> BR["♟️ Best response"]
    BR --> NE["Nash equilibrium"]
    NE --> EX["Exploitability<br/>NashConv"]
    EQ --> ICM["🏆 ICM<br/>(tournaments)"]
    classDef p fill:#ddf4ff,stroke:#0969da,color:#0d1117
    classDef s fill:#fff8c5,stroke:#bf8700,color:#0d1117
    classDef g fill:#dafbe1,stroke:#1a7f37,color:#0d1117
    class P,EV,EQ,ICM p
    class V,N,CI,T s
    class BR,NE,EX g
```

## 📑 Contents

| section | notions |
| --- | --- |
| 🎲 [1. Probability and expected value](#section-probability) | [probability](#probability) · [conditional probability](#conditional-probability) · [independence](#independence) · [expected value](#expected-value) · [range](#range) · [equity](#equity) · [realisation](#realisation) · [denied equity](#denied-equity) · [pot odds](#pot-odds) · [break-even](#break-even) |
| 📈 [2. Variance and the long run](#section-variance) | [variance](#variance) · [standard deviation](#standard-deviation) · [normal distribution](#normal-distribution) · [central limit theorem](#central-limit-theorem) · [law of large numbers](#law-of-large-numbers) · [square-root law](#square-root-law) · [winrate](#winrate) |
| 🔬 [3. Measuring from data](#section-data) | [sample](#sample) · [standard error](#standard-error) · [confidence interval](#confidence-interval) · [power](#power) · [non-inferiority](#non-inferiority) · [multiple comparisons](#multiple-comparisons) · [hold-out set](#hold-out) · [pre-registration](#pre-registration) · [Monte Carlo](#monte-carlo) · [bootstrap](#bootstrap) · [correlation](#correlation) · [persistence](#persistence) · [Pareto / 80-20](#pareto) · [concentration curve](#concentration-curve) |
| ♟️ [4. Game theory](#section-game-theory) | [Kuhn poker](#kuhn-poker) · [information set](#information-set) · [zero-sum](#zero-sum) · [mixed strategy](#mixed-strategy) · [best response](#best-response) · [Nash equilibrium](#nash-equilibrium) · [game value](#game-value) · [indifference](#indifference) · [MDF](#mdf) · [exploitability](#exploitability) · [NashConv](#nashconv) · [regret and CFR](#regret) · [abstraction](#abstraction) · [node locking](#node-locking) |
| 🏆 [5. Tournaments](#section-tournaments) | [ICM](#icm) · [Harville model](#harville) |

---

<a id="section-probability"></a>
## 🎲 1. Probability and expected value

<a id="probability"></a>
### Probability

A number between 0 and 1 (or 0 % and 100 %) saying how often an event
happens in the long run: 0 never, 1 always. When all outcomes are equally
likely, it is a count:

```math
\Pr[A] = \frac{\text{number of outcomes where } A \text{ happens}}{\text{total number of outcomes}} .
```

**Poker example.** There are 1 326 two-card starting hands and 78 of them
are pocket pairs (13 ranks × 6 ways), so $\Pr[\text{pair}] = 78/1326 \approx 5.9$ %.

Three rules cover most of the sheets:

* **complement**: $\Pr[\text{not } A] = 1 - \Pr[A]$;
* **or**, for events that cannot happen together: add the probabilities;
* **and**, for [independent](#independence) events: multiply them.

<a id="conditional-probability"></a>
### Conditional probability

The probability of $A$ **once you know** that $B$ happened, written
$\Pr[A \mid B]$ ("A given B"):

```math
\Pr[A \mid B] = \frac{\Pr[A \text{ and } B]}{\Pr[B]} .
```

**Poker example** (EXP-001). In Kuhn poker the first player bets a Jack
with probability $\alpha$ and a King with probability $3\alpha$. Knowing
that a bet was made, the chance it is a Jack is
$\alpha / (\alpha + 3\alpha) = 1/4$: one bluff for three value bets.
Reading a bet is always a conditional probability.

<a id="independence"></a>
### Independence

Two events are **independent** when knowing one tells you nothing about
the other: $\Pr[A \text{ and } B] = \Pr[A] \cdot \Pr[B]$. Separate hands at
a table are close to independent, which is why their
[variances](#variance) add up.

> [!WARNING]
> Decisions made on the same board, in the same hand or the same session
> are often **not** independent. Treating them as independent makes
> [confidence intervals](#confidence-interval) too narrow (HEUR-001,
> STAT-004); [cluster bootstrap](#bootstrap) and per-cluster
> [standard errors](#standard-error) fix this.

<a id="expected-value"></a>
### Expected value (EV)

The average result of a decision if you could repeat it many times: each
possible result $x_i$ weighted by its [probability](#probability) $p_i$.

```math
\text{EV} = \sum_i p_i \, x_i = p_1 x_1 + p_2 x_2 + \dots
```

**Poker example.** The pot is 20 and the opponent bets 10. You call 10 to
win 30 (the pot plus the bet) and you win 25 % of the time:

```math
\text{EV(call)} = 0.25 \times (+30) + 0.75 \times (-10) = 7.5 - 7.5 = 0 .
```

```mermaid
flowchart LR
    C(["Call 10"]) -->|"25 %"| W["+30"]
    C -->|"75 %"| L["−10"]
    W & L --> E["EV = 0.25 × 30 − 0.75 × 10 = 0"]
    classDef good fill:#dafbe1,stroke:#1a7f37,color:#0d1117
    classDef bad fill:#ffebe9,stroke:#cf222e,color:#0d1117
    classDef info fill:#ddf4ff,stroke:#0969da,color:#0d1117
    class W good
    class L bad
    class E info
```

A decision is judged by the **difference** in EV between the options you
actually have (bet *versus* check, call *versus* fold), not by its EV
alone: see EV-001 and EV-003. EV says nothing about how much results swing
around it: that is [variance](#variance).

<a id="range"></a>
### Range

All the hands a player can hold in a given spot, each with its
[probability](#probability). Mathematically a range is a probability
distribution over hands: its weights add up to 1. "Half better hands, half
air" is a range with two groups of weight 0.5 each.

<a id="equity"></a>
### Equity

The share of the pot a hand would win if all remaining cards were dealt
and nobody bet again; a tie counts as half a win:

```math
e = \Pr[\text{win}] + \tfrac12 \Pr[\text{tie}] .
```

Against a [range](#range), it is the average over the opponent's hands,
weighted by their probabilities. **Example** (EQ-001): on a Ts 9d 2c flop,
QsJh has 43.5 % equity against 8c8d. Equity is computed by listing every
possible board (exact enumeration) or by dealing many random boards
([Monte Carlo](#monte-carlo)).

Equity is **not** what a hand earns once betting is involved: see
[realisation](#realisation).

<a id="realisation"></a>
### Equity realisation

What a hand actually earns, divided by what its raw [equity](#equity)
promises in a pot of size $P$:

```math
R = \frac{\text{EV}}{e \cdot P} .
```

$R = 1$: the hand earns exactly its equity. $R \lt 1$: it under-realises
(it folds too often, or gets bluffed). $R \gt 1$: it over-realises (it wins
bigger pots when it hits). EQ-001 is about this gap.

<a id="denied-equity"></a>
### Denied equity (fold equity)

When an opponent folds, they give up the [equity](#equity) their hand had;
you win the whole pot instead of your share. With a fraction $f$ of hands
folding and your equity $e_F$ against them:

```math
\text{equity denied} = f \cdot P \,(1 - e_F) .
```

If the folding hands had no chance ($e_F = 1$), nothing is denied: they
would have lost anyway (EV-001, EV-002).

<a id="pot-odds"></a>
### Pot odds

The **price** of a call: what you put in compared with the pot you can
win. Facing a bet $B$ into a pot $P$, a call is worth it on
[equity](#equity) alone when

```math
e \;\ge\; \frac{B}{P + 2B} \qquad \text{(your call divided by the final pot)} .
```

**Example.** Pot 10, bet 20: you need $20 / 50 = 40$ % equity. Pot odds
tell the **caller** whether to call; they do not tell the bettor whether
the bet was good (EV-001).

<a id="break-even"></a>
### Break-even point

The value of a [probability](#probability) at which two options have the
same [EV](#expected-value). If calling gives $W$ when you win and $L$ when
you lose, and folding keeps $F$:

```math
p \cdot W + (1 - p) \cdot L = F
\quad\Longleftrightarrow\quad
p^{\ast} = \frac{F - L}{W - L} .
```

Above $p^{\ast}$ call, below fold. [Pot odds](#pot-odds) are the special
case of a cash game; [ICM](#icm) changes $W$, $L$ and $F$ in a tournament
(ICM-001: 60.7 % instead of 50 %).

---

<a id="section-variance"></a>
## 📈 2. Variance and the long run

<a id="variance"></a>
### Variance

How far results typically land from their [expected value](#expected-value),
measured as the average **squared** gap:

```math
\mathrm{Var}(X) = \mathbb E\bigl[(X - \mu)^2\bigr], \qquad \mu = \mathbb E[X] .
```

For [independent](#independence) results, variances **add up**:
$\mathrm{Var}(X + Y) = \mathrm{Var}(X) + \mathrm{Var}(Y)$.
That simple rule is behind the whole of section 2. Its unit is squared
(bb²), so in practice one reads its square root, the
[standard deviation](#standard-deviation).

<a id="standard-deviation"></a>
### Standard deviation

The square root of the [variance](#variance), $\sigma = \sqrt{\mathrm{Var}}$,
in the same unit as the results. It is the typical size of a swing. In
no-limit hold'em, a standard deviation around **100 bb per 100 hands** is a
usual order of magnitude (the STAT sheets use this value).

<a id="normal-distribution"></a>
### Normal distribution

The bell curve. A normal result with mean $\mu$ and standard deviation
$\sigma$ falls within

| distance from the mean | how often |
| --- | --- |
| ± 1 σ | 68 % |
| ± 1.96 σ | **95 %** (the usual interval) |
| ± 3 σ | 99.7 % |

$\Phi(z)$ is the probability that a standard normal (mean 0, sd 1) is
below $z$; $\varphi$ is its density, the height of the bell. The
[central limit theorem](#central-limit-theorem) explains why poker totals
are close to normal.

<a id="central-limit-theorem"></a>
### Central limit theorem

The sum (or average) of many [independent](#independence) results is
**approximately normal**, whatever the distribution of a single result.
One hand of poker is far from a bell curve (mostly small losses, a few big
pots), but the total over thousands of hands is close to one. This is what
lets STAT-002 and STAT-003 use [normal](#normal-distribution) formulas.

<a id="law-of-large-numbers"></a>
### Law of large numbers

The **average** result per hand gets closer and closer to the
[expected value](#expected-value) as the number of hands grows. It is
often misread as "luck evens out": the average settles, but the gap
between the **total** and its expectation keeps growing, like $\sqrt n$
(see the [square-root law](#square-root-law) and STAT-003).

<a id="square-root-law"></a>
### Square-root law

For $n$ [independent](#independence) blocks, each with standard deviation
$\sigma$:

```math
\underbrace{\text{sd of the total} = \sigma\sqrt n}_{\text{grows}}
\qquad\qquad
\underbrace{\text{sd of the average} = \sigma / \sqrt n}_{\text{shrinks}}
```

Four times more hands give **twice** the precision, not four times. With
$\sigma$ = 100 bb/100:

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#cf222e, #0969da"}}}}%%
xychart-beta
    title "Swing compared with 10 000 hands: total (red) and winrate (blue)"
    x-axis "hands" ["10k", "40k", "90k", "160k", "250k"]
    y-axis "× the swing at 10k hands" 0 --> 5
    line [1, 2, 3, 4, 5]
    line [1, 0.5, 0.33, 0.25, 0.2]
```

At 10 000 hands the total swings by about 1 000 bb and the winrate by about
10 bb/100; at 250 000 hands, 5 000 bb and 2 bb/100: the total swings more and more while the winrate settles.

<a id="winrate"></a>
### Winrate (bb/100)

Average result in big blinds per 100 hands. The **true** winrate is the
[expected value](#expected-value) of a player's strategy; the **observed**
winrate is the true one plus luck. Telling them apart takes a
[confidence interval](#confidence-interval) and, usually, a very large
[sample](#sample) (STAT-002).

---

<a id="section-data"></a>
## 🔬 3. Measuring from data

<a id="sample"></a>
### Sample and sample size

The data you actually observed: hands, decisions, sessions or players. Its
size $n$ drives precision through the [square-root law](#square-root-law).
A sample is one draw among many possible ones: another month of play would
give other numbers.

<a id="standard-error"></a>
### Standard error

The [standard deviation](#standard-deviation) of an **estimate** (a mean, a
share, a difference), i.e. how much it would move from one
[sample](#sample) to another. For a mean of $n$ independent values:

```math
\text{SE} = \frac{\sigma}{\sqrt n} .
```

For an equity estimated with $N$ random boards,
$\text{SE} = \sqrt{e(1 - e)/N}$ (EQ-001).

<a id="confidence-interval"></a>
### Confidence interval

A range of values built from the data so that, in 95 % of samples, it
contains the true value:

```math
\text{estimate} \;\pm\; 1.96 \times \text{SE} .
```

**Example** (STAT-002): 5 bb/100 over 50 000 hands with $\sigma$ = 100
gives $5 \pm 8.8$, i.e. −3.8 to +13.8. The interval contains 0, so the data
cannot rule out a losing player. A **one-sided bound** keeps only one end
(the upper end with $1.645 \times \text{SE}$ at 95 %).

<a id="power"></a>
### Statistical power

The probability that a study reaches the right conclusion when the effect
it looks for is real. A small study has low power: it often ends
"inconclusive" or, with a badly chosen test, wrongly "no difference".
Power should be computed **before** collecting data (HEUR-001).

<a id="non-inferiority"></a>
### Non-inferiority test and margin

"Not significantly worse" does **not** mean "as good": a small study almost
never finds a significant difference. A non-inferiority test fixes in
advance a **margin** $\delta$, the largest difference that would not matter,
and concludes only if the upper [confidence bound](#confidence-interval)
of the difference stays below it:

```math
\hat D + z \cdot \text{SE}(\hat D) \;\lt\; \delta .
```

```mermaid
flowchart LR
    I{"Where is the<br/>confidence interval?"} -->|"all below δ"| OK["✅ within the margin"]
    I -->|"all above δ"| F["❌ worse than the margin"]
    I -->|"straddles δ"| U["⚠️ inconclusive"]
    classDef good fill:#dafbe1,stroke:#1a7f37,color:#0d1117
    classDef bad fill:#ffebe9,stroke:#cf222e,color:#0d1117
    classDef warn fill:#fff8c5,stroke:#bf8700,color:#0d1117
    class OK good
    class F bad
    class U warn
```

<a id="multiple-comparisons"></a>
### Multiple comparisons (Bonferroni)

Test 20 things at the 5 % level and, on average, one comes out
"significant" by luck alone. The Bonferroni correction tests each of $k$
hypotheses at level $\alpha / k$ instead of $\alpha$.

<a id="hold-out"></a>
### Hold-out set

Data kept aside and used **once**, for the final test, after everything
else (the rule, its settings) has been chosen on separate development
data. A rule judged on the data that built it looks better than it is.

<a id="pre-registration"></a>
### Pre-registration

Writing down, **before** seeing the data, the hypothesis, the measure, the
thresholds (margin, band, α), the sample split and the analysis. It stops
"trying things until something works" from passing for a result. Template:
[PREREGISTRATION_TEMPLATE.md](PREREGISTRATION_TEMPLATE.md).

<a id="monte-carlo"></a>
### Monte Carlo simulation

Estimating a number by simulating a random process many times and
averaging. Its error shrinks like $1/\sqrt N$ with the number $N$ of
simulations ([square-root law](#square-root-law)), and fixing the random
**seed** makes the result reproducible.

<a id="bootstrap"></a>
### Bootstrap

Estimating the uncertainty of a number by recomputing it on many fake
samples drawn **with replacement** from the real one. A **cluster
bootstrap** resamples whole groups (sessions, boards) rather than single
decisions, to respect the correlation inside each group (STAT-004).

<a id="correlation"></a>
### Correlation

A number $r$ between −1 and 1 measuring how two quantities move together:
1 = perfectly together, 0 = no linear link, −1 = perfectly opposite.
Correlation is not causation, and $r = 0$ does not mean "no link at all",
only no straight-line one.

<a id="persistence"></a>
### Persistence

The [correlation](#correlation) between the same players' results in two
separate periods. If results are true skill $T$ plus independent noise $N$:

```math
r = \frac{\mathrm{Var}(T)}{\mathrm{Var}(T) + \mathrm{Var}(N)} .
```

With zero skill $r = 0$; a clearly positive $r$ is evidence of skill
(STAT-001).

<a id="pareto"></a>
### Pareto principle (80/20)

The idea that a small share of the units (players, spots) carries most of
a total. It is a **shape to measure**, not a law: under pure luck the top
20 % of players already take about 70 % of the profits,
$e^{-z^2/2} \approx 0.70$ with $z \approx 0.84$ (STAT-001).

<a id="concentration-curve"></a>
### Concentration curve

Rank the units from largest to smallest and plot the cumulative share of
the total carried by the top fraction $x$:

```math
C(x) = \frac{\text{sum of the largest } x \cdot n \text{ values}}{\text{sum of all } n \text{ values}} .
```

$C(x) = x$ when all units are equal; "80/20" means $C(0.2) \approx 0.8$.
The curve depends on how units are grouped, and noisy estimates inflate it
(STAT-004, STAT-005).

---

<a id="section-game-theory"></a>
## ♟️ 4. Game theory

<a id="kuhn-poker"></a>
### Kuhn poker

The smallest poker game with bluffing (Kuhn, 1950): three cards
(J < Q < K), one card each, an ante of 1, one bet size of 1. It is small
enough to compute everything exactly, which makes it the laboratory of
the GTO sheets.

<a id="information-set"></a>
### Information set

A decision point **as the player sees it**: their own cards and the actions
so far, but not the opponent's cards. A strategy chooses one action
frequency per information set. Kuhn poker has 12.

<a id="zero-sum"></a>
### Zero-sum game

What one player wins, the others lose: the payoffs always add up to 0.
Heads-up poker without rake is zero-sum; a **rake** breaks this (the house
takes a share), and so do side deals. The strongest results of game
theory (the [game value](#game-value)) hold only for two-player zero-sum
games.

<a id="mixed-strategy"></a>
### Mixed and pure strategies

A **pure** strategy always takes the same action in a spot. A **mixed**
strategy randomises: call 1/3, fold 2/3. Mixing is not indecision: it keeps
the opponent [indifferent](#indifference), so they cannot exploit a
predictable choice (GTO-003).

<a id="best-response"></a>
### Best response

The most profitable strategy against **one fixed** opponent strategy. It
is the "exploitative" play: maximal against that opponent, but possibly
very bad against another one.

<a id="nash-equilibrium"></a>
### Nash equilibrium (GTO)

A set of strategies, one per player, where each is a
[best response](#best-response) to the others: nobody gains by changing
**only their own** strategy (Nash, 1951). In poker language, playing "GTO"
means playing an equilibrium strategy.

```mermaid
flowchart LR
    S1["Strategy of P1"] -->|"best response to"| S2["Strategy of P2"]
    S2 -->|"best response to"| S1
    S1 & S2 --> E["Equilibrium:<br/>no player gains<br/>by changing alone"]
    classDef good fill:#dafbe1,stroke:#1a7f37,color:#0d1117
    classDef info fill:#ddf4ff,stroke:#0969da,color:#0d1117
    class S1,S2 info
    class E good
```

A game can have **many** equilibria (EXP-001), and with three or more
players an equilibrium guarantees nothing against players who change
together (GTO-002).

<a id="game-value"></a>
### Game value and minimax

In a two-player [zero-sum](#zero-sum) game, the **minimax theorem**
(von Neumann, 1928) says there is a number $v$ such that player 1 can
guarantee winning at least $v$ and player 2 can guarantee that player 1
wins at most $v$:

```math
\max_{s_1} \min_{s_2} u(s_1, s_2) = v = \min_{s_2} \max_{s_1} u(s_1, s_2) .
```

[Equilibrium](#nash-equilibrium) strategies are exactly those guarantees.
In Kuhn poker $v = -1/18$ for the first player.

<a id="indifference"></a>
### Indifference

A player is indifferent between two actions when they have exactly the
same [EV](#expected-value); any mix of them is then equally good. At
equilibrium, a player who mixes is indifferent, and the opponent's
frequencies are what make them so. This is how equilibrium frequencies are
computed by hand (EXP-001, GTO-003).

<a id="mdf"></a>
### Minimum defence frequency (MDF)

Facing a bet $B$ into a pot $P$, the share of hands the defender must
continue with so that a pure bluff gains nothing:

```math
\text{MDF} = \frac{P}{P + B} .
```

Pot-sized bet: 1/2; bet of twice the pot: 1/3. It is a property of the
equilibrium of a simple game, not a rule to follow against every opponent
(GTO-002).

<a id="exploitability"></a>
### Exploitability

How much a strategy loses against an opponent who knows it and plays the
[best response](#best-response), compared with the
[game value](#game-value). Zero exactly for an equilibrium strategy. In
this repository, exploitability = [NashConv](#nashconv) / 2.

<a id="nashconv"></a>
### NashConv

The distance of a pair of strategies from equilibrium: what player 1 would
gain by switching to a best response, plus what player 2 would gain.

```math
\text{NashConv} = \bigl(\text{BR gain of P1}\bigr) + \bigl(\text{BR gain of P2}\bigr) \ge 0 .
```

An approximate equilibrium with NashConv $\varepsilon$ still guarantees at
least $v - \varepsilon$ (GTO-002). Tools differ by a factor 2 in what they
call "exploitability": always check the convention.

<a id="regret"></a>
### Regret and CFR

The **regret** of an action is how much more you would have won by always
taking it. **CFR** (counterfactual regret minimisation, Zinkevich et al.,
2007) plays a game against itself many times, shifting frequency towards
actions with positive regret. In two-player zero-sum games the **average**
strategy converges to an equilibrium; its [NashConv](#nashconv) measures
how close it is.

<a id="abstraction"></a>
### Abstraction

The simplified game a solver actually solves: fewer bet sizes, fixed
ranges, a pruned tree. A solver's guarantees hold in the abstract game;
carrying them to the real game needs a proof or a measurement (GTO-002: an
exact equilibrium of the abstract game overstates its real worst case by
1/8 pot).

<a id="node-locking"></a>
### Node locking

Fixing the opponent's strategy at some spot to an **estimate**, then
solving for the [best response](#best-response). It changes an assumption;
it adds no information. If the estimate is wrong, the locked answer can
lose more than the equilibrium (GTO-002).

---

<a id="section-tournaments"></a>
## 🏆 5. Tournaments

<a id="icm"></a>
### ICM (Independent Chip Model)

Turns tournament stacks into expected prize money, using the
[Harville model](#harville) for finishing probabilities:

```math
\text{ICM}_i = \sum_k \text{payout}_k \cdot \Pr[i \text{ finishes } k\text{-th}] .
```

Chips are not money: doubling a stack does not double its prize, so
calling all-in needs more [equity](#equity) than in a cash game (ICM-001).

<a id="harville"></a>
### Harville model

The rule behind ICM (Harville, 1973): the probability of finishing first is
the share of the chips, $s_i / S$; second place is then drawn the same way
among the remaining players, and so on. It ignores skill, position and
blinds: it is a model, not the true value of a stack.

---

## 📍 Where each notion is used

The sheets that link to each entry. This table is rebuilt by
`poker_claims_lab render`.
`python -m poker_claims_lab render` runs the same code when the environment's
scripts directory is not on `PATH`.

<!-- BEGIN GENERATED USAGE -->
| notion | sheets |
| --- | --- |
| [Probability](#probability) | [EQ-001](../claims/EQ-001.md) · [EV-001](../claims/EV-001.md) · [EXP-001](../claims/EXP-001.md) · [EXP-002](../claims/EXP-002.md) · [GTO-002](../claims/GTO-002.md) · [GTO-003](../claims/GTO-003.md) · [ICM-001](../claims/ICM-001.md) · [STAT-003](../claims/STAT-003.md) |
| [Conditional probability](#conditional-probability) | — |
| [Independence](#independence) | [EQ-001](../claims/EQ-001.md) · [HEUR-001](../claims/HEUR-001.md) · [STAT-001](../claims/STAT-001.md) · [STAT-002](../claims/STAT-002.md) · [STAT-003](../claims/STAT-003.md) · [STAT-004](../claims/STAT-004.md) · [STAT-005](../claims/STAT-005.md) |
| [Expected value (EV)](#expected-value) | [EV-001](../claims/EV-001.md) · [EV-002](../claims/EV-002.md) · [EV-003](../claims/EV-003.md) · [EXP-001](../claims/EXP-001.md) · [EXP-002](../claims/EXP-002.md) · [GTO-002](../claims/GTO-002.md) · [GTO-003](../claims/GTO-003.md) · [HEUR-001](../claims/HEUR-001.md) · [STAT-003](../claims/STAT-003.md) · [STAT-004](../claims/STAT-004.md) · [STAT-005](../claims/STAT-005.md) |
| [Range](#range) | [EV-001](../claims/EV-001.md) · [EV-002](../claims/EV-002.md) · [EV-003](../claims/EV-003.md) · [GTO-002](../claims/GTO-002.md) |
| [Equity](#equity) | [EQ-001](../claims/EQ-001.md) · [EV-001](../claims/EV-001.md) · [EV-002](../claims/EV-002.md) · [EV-003](../claims/EV-003.md) · [ICM-001](../claims/ICM-001.md) |
| [Equity realisation](#realisation) | [EQ-001](../claims/EQ-001.md) · [EV-003](../claims/EV-003.md) |
| [Denied equity (fold equity)](#denied-equity) | [EV-002](../claims/EV-002.md) |
| [Pot odds](#pot-odds) | [EV-001](../claims/EV-001.md) |
| [Break-even point](#break-even) | [ICM-001](../claims/ICM-001.md) |
| [Variance](#variance) | [EQ-001](../claims/EQ-001.md) · [STAT-001](../claims/STAT-001.md) · [STAT-002](../claims/STAT-002.md) · [STAT-003](../claims/STAT-003.md) · [STAT-004](../claims/STAT-004.md) |
| [Standard deviation](#standard-deviation) | [STAT-001](../claims/STAT-001.md) · [STAT-002](../claims/STAT-002.md) · [STAT-003](../claims/STAT-003.md) |
| [Normal distribution](#normal-distribution) | [HEUR-001](../claims/HEUR-001.md) · [STAT-001](../claims/STAT-001.md) · [STAT-002](../claims/STAT-002.md) · [STAT-003](../claims/STAT-003.md) |
| [Central limit theorem](#central-limit-theorem) | [STAT-002](../claims/STAT-002.md) · [STAT-003](../claims/STAT-003.md) |
| [Law of large numbers](#law-of-large-numbers) | [STAT-003](../claims/STAT-003.md) |
| [Square-root law](#square-root-law) | [EQ-001](../claims/EQ-001.md) · [STAT-002](../claims/STAT-002.md) · [STAT-003](../claims/STAT-003.md) |
| [Winrate (bb/100)](#winrate) | [COMPLEX-001](../claims/COMPLEX-001.md) · [STAT-001](../claims/STAT-001.md) · [STAT-002](../claims/STAT-002.md) · [STAT-003](../claims/STAT-003.md) · [STAT-004](../claims/STAT-004.md) · [STAT-005](../claims/STAT-005.md) |
| [Sample and sample size](#sample) | [EXP-002](../claims/EXP-002.md) · [HEUR-001](../claims/HEUR-001.md) · [STAT-002](../claims/STAT-002.md) · [STAT-004](../claims/STAT-004.md) · [STAT-005](../claims/STAT-005.md) |
| [Standard error](#standard-error) | [EQ-001](../claims/EQ-001.md) · [HEUR-001](../claims/HEUR-001.md) · [STAT-002](../claims/STAT-002.md) · [STAT-005](../claims/STAT-005.md) |
| [Confidence interval](#confidence-interval) | [EQ-001](../claims/EQ-001.md) · [HEUR-001](../claims/HEUR-001.md) · [STAT-002](../claims/STAT-002.md) |
| [Statistical power](#power) | [HEUR-001](../claims/HEUR-001.md) |
| [Non-inferiority test and margin](#non-inferiority) | [HEUR-001](../claims/HEUR-001.md) |
| [Multiple comparisons (Bonferroni)](#multiple-comparisons) | [HEUR-001](../claims/HEUR-001.md) |
| [Hold-out set](#hold-out) | [HEUR-001](../claims/HEUR-001.md) · [STAT-004](../claims/STAT-004.md) · [STAT-005](../claims/STAT-005.md) |
| [Pre-registration](#pre-registration) | [HEUR-001](../claims/HEUR-001.md) · [STAT-004](../claims/STAT-004.md) · [STAT-005](../claims/STAT-005.md) |
| [Monte Carlo simulation](#monte-carlo) | [EQ-001](../claims/EQ-001.md) |
| [Bootstrap](#bootstrap) | [STAT-004](../claims/STAT-004.md) |
| [Correlation](#correlation) | [HEUR-001](../claims/HEUR-001.md) · [STAT-001](../claims/STAT-001.md) · [STAT-004](../claims/STAT-004.md) · [STAT-005](../claims/STAT-005.md) |
| [Persistence](#persistence) | [STAT-001](../claims/STAT-001.md) |
| [Pareto principle (80/20)](#pareto) | [STAT-001](../claims/STAT-001.md) · [STAT-004](../claims/STAT-004.md) · [STAT-005](../claims/STAT-005.md) |
| [Concentration curve](#concentration-curve) | [STAT-004](../claims/STAT-004.md) · [STAT-005](../claims/STAT-005.md) |
| [Kuhn poker](#kuhn-poker) | [COMPLEX-001](../claims/COMPLEX-001.md) · [EXP-001](../claims/EXP-001.md) · [GTO-001](../claims/GTO-001.md) · [GTO-003](../claims/GTO-003.md) |
| [Information set](#information-set) | [COMPLEX-001](../claims/COMPLEX-001.md) · [GTO-003](../claims/GTO-003.md) |
| [Zero-sum game](#zero-sum) | [COMPLEX-001](../claims/COMPLEX-001.md) · [GTO-001](../claims/GTO-001.md) · [GTO-002](../claims/GTO-002.md) |
| [Mixed and pure strategies](#mixed-strategy) | [GTO-003](../claims/GTO-003.md) |
| [Best response](#best-response) | [COMPLEX-001](../claims/COMPLEX-001.md) · [EXP-001](../claims/EXP-001.md) · [EXP-002](../claims/EXP-002.md) · [GTO-001](../claims/GTO-001.md) · [GTO-002](../claims/GTO-002.md) · [GTO-003](../claims/GTO-003.md) · [HEUR-001](../claims/HEUR-001.md) |
| [Nash equilibrium (GTO)](#nash-equilibrium) | [COMPLEX-001](../claims/COMPLEX-001.md) · [EXP-001](../claims/EXP-001.md) · [EXP-002](../claims/EXP-002.md) · [GTO-001](../claims/GTO-001.md) · [GTO-002](../claims/GTO-002.md) · [GTO-003](../claims/GTO-003.md) · [HEUR-001](../claims/HEUR-001.md) |
| [Game value and minimax](#game-value) | [COMPLEX-001](../claims/COMPLEX-001.md) · [EXP-001](../claims/EXP-001.md) · [GTO-001](../claims/GTO-001.md) · [GTO-002](../claims/GTO-002.md) · [GTO-003](../claims/GTO-003.md) |
| [Indifference](#indifference) | [EXP-001](../claims/EXP-001.md) · [EXP-002](../claims/EXP-002.md) · [GTO-002](../claims/GTO-002.md) · [GTO-003](../claims/GTO-003.md) |
| [Minimum defence frequency (MDF)](#mdf) | [GTO-002](../claims/GTO-002.md) |
| [Exploitability](#exploitability) | [EXP-001](../claims/EXP-001.md) · [GTO-001](../claims/GTO-001.md) · [GTO-002](../claims/GTO-002.md) · [GTO-003](../claims/GTO-003.md) |
| [NashConv](#nashconv) | [GTO-002](../claims/GTO-002.md) |
| [Regret and CFR](#regret) | [EQ-001](../claims/EQ-001.md) · [GTO-002](../claims/GTO-002.md) · [HEUR-001](../claims/HEUR-001.md) |
| [Abstraction](#abstraction) | [GTO-002](../claims/GTO-002.md) |
| [Node locking](#node-locking) | [GTO-002](../claims/GTO-002.md) |
| [ICM (Independent Chip Model)](#icm) | [ICM-001](../claims/ICM-001.md) |
| [Harville model](#harville) | [ICM-001](../claims/ICM-001.md) |
<!-- END GENERATED USAGE -->
