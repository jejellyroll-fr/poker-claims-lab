# Data contract for authorised hand-history exports

The empirical claims ([STAT-001](../claims/STAT-001.md), [STAT-004](../claims/STAT-004.md),
[STAT-005](../claims/STAT-005.md), [HEUR-001](../claims/HEUR-001.md)) need real
hands. This page fixes the **only** shape in which such data may enter an
analysis, what may be committed, and what may never be.

> **Status: contract defined, no dataset authorised yet.** Raw and derived
> hand histories are **not** in this repository and must never be. Nothing
> below constitutes a licence to use anybody's data: the maintainer must
> obtain written, consented or licensed access first, and record it in the
> preregistration before any file is opened.

```mermaid
flowchart LR
    R["Raw FPDB export<br/>(private, never here)"] --> A["Anonymise + hash ids<br/>(outside this repo)"]
    A --> C["Contract CSV<br/>18 declared columns"]
    C --> V["fpdb.validate_rows<br/>(this repo, synthetic fixtures)"]
    V --> P["Preregistered analysis<br/>scripts + notebook"]
    P --> D["Aggregates, intervals,<br/>effect sizes (shareable)"]
    R -. "must not cross" .-> X["Published repository"]
    C -. "must not cross" .-> X
```

## 1. What may enter an analysis

| item | rule |
| --- | --- |
| legal basis | written consent or a licence that permits research use and derived aggregates; recorded with the dataset (not the personal data) |
| identifiers | `player_id`, `hand_id`, `session_id` are **opaque hashes**: 16-64 lowercase hex characters, produced with a secret salt outside this repository |
| names, screen names, aliases, e-mails, IPs, avatars, account ids | never exported, never committed; the validator rejects any column whose name suggests one |
| stakes, dates | stake as a label (`NL50`), timestamps in UTC; exact dates may be coarsened to the day |
| money | everything in big blinds (`bb`), never in currency |
| volume | `volume_hands` is the only volume measure; it must be consistent per player and period |
| derived artifacts | aggregates whose smallest cell has at least `MIN_CELL = 20` decisions and at least 5 clusters; no per-player rows, no per-hand rows |
| repository | code, contract, synthetic fixtures, preregistrations, aggregate tables and intervals only |

## 2. The export format

One CSV (UTF-8, comma separated, header row) or the equivalent JSON array of
objects, **one row per decision**. The column set is closed: an unknown column
is an error, so a newer exporter cannot smuggle fields in.

| column | type | units | required | meaning |
| --- | --- | --- | --- | --- |
| `decision_id` | opaque string | — | yes | unique per decision; the join key for every result |
| `hand_id` | opaque id | — | yes | hashed hand identifier |
| `session_id` | opaque id | — | yes | hashed session; the default independent cluster |
| `player_id` | opaque id | — | yes | hashed player; the unit of the persistence analysis |
| `played_at` | ISO-8601 datetime with timezone | UTC | yes | when the decision was played |
| `stake` | enum label | — | yes | `NL50`, `PLO100`, or `0.5/1` |
| `n_players` | integer | players | yes | 2-9 |
| `street` | enum | — | yes | `preflop`, `flop`, `turn`, `river` |
| `spot_class` | enum | — | yes | one label of the fixed taxonomy (section 3) |
| `taxonomy_version` | enum | — | yes | must be `spot-taxonomy-v1` |
| `action_taken` | enum | — | yes | `fold`, `check`, `call`, `bet`, `raise` |
| `pot_bb` | float | bb | yes | pot before the decision, > 0 |
| `stack_bb` | float | bb | yes | effective stack behind, > 0 |
| `rake_bb` | float | bb | yes | rake actually taken, >= 0 and < pot |
| `ev_loss_bb` | float | bb per decision | yes | signed EV of the action taken minus the reference policy's best action; positive = the player lost EV |
| `reference_policy` | enum | — | yes | `equilibrium-v1` or `population-v1`; fixed per study, checked by the validator |
| `board_family` | label | — | yes | suit-canonical board family, 1-32 chars of `A-Za-z0-9_-`; the leakage guard for splits |
| `board_texture` | enum | — | yes | `dry`, `wet` or `none` (preflop); the feature class the heuristic uses, and the cell key for paired comparisons |
| `split` | enum | — | yes | `development` or `holdout`, fixed **before** analysis |
| `volume_hands` | integer | hands | yes | hands played by that player in the declared window |

Units are checked, not converted: a file in currency or in chips per 100
hands is rejected rather than rescaled silently.

### Taxonomy (`spot-taxonomy-v1`)

A partition: every decision carries exactly one label.

| label | meaning |
| --- | --- |
| `rfi_btn` | opening raise from the button, nobody in yet |
| `rfi_co` | opening raise from the cutoff |
| `rfi_sb` | opening raise from the small blind |
| `vs_rfi_bb` | big blind facing a single raise |
| `vs_rfi_ip` | in position facing a single raise |
| `3bet_pot_ip` | 3-bet pot, in position |
| `3bet_pot_oop` | 3-bet pot, out of position |
| `srp_ip_flop` | single-raised pot, in position, flop |
| `srp_oop_flop` | single-raised pot, out of position, flop |
| `srp_turn` | single-raised pot, turn |
| `srp_river` | single-raised pot, river |
| `multiway_flop` | three or more players to the flop |

Changing this list is a new taxonomy version, and every preregistration says
which version it used.

## 3. Missingness and exclusions

Every exclusion is declared before the analysis and counted, never dropped
silently:

* decisions where the reference policy has no value (`equilibrium-v1` outside
  its abstraction) are exported as `ev_loss_bb` **missing** — the validator
  rejects the empty string, so the exporter must omit the row and log it;
* the analysis reports the number of decisions requested, exported, analysed
  and excluded, with a reason for each exclusion class;
* a stratum with fewer than the pre-registered `MIN_DECISIONS` is pooled
  ([`spots.pool_sparse`](../src/poker_claims_lab/spots.py)) or excluded, as
  preregistered — never silently kept in a ranking;
* zero positive total means the concentration is *undefined*, not 0 % and not
  100 % ([spots.BootstrapTopShare](../src/poker_claims_lab/spots.py)).

## 4. Leakage guards

| dependency | guard |
| --- | --- |
| same session in both splits | rejected by the validator |
| same `board_family` in both splits | rejected by the validator |
| suit-isomorphic boards | boards are exported suit-canonical, so `AsKs7d` and `AhKh7c` share a family |
| repeated boards / shared runouts | split by `board_family`, never by decision |
| the same player on both sides | allowed only with disjoint sessions; the validator reports it and the analysis clusters by player |
| time | holdout sessions are strictly later than development sessions for the persistence study |
| tuning | nothing from the holdout set is used to choose the heuristic, margin, taxonomy or reference policy |

## 5. What is committed where

| committed | never committed |
| --- | --- |
| this contract, the taxonomy, the preregistrations | raw or partially anonymised hand histories |
| `src/poker_claims_lab/fpdb.py` and synthetic fixtures | any file with a real `player_id`, `hand_id` or `session_id` |
| aggregate tables, intervals, effect sizes, exclusion counts | per-player or per-hand tables, even aggregated, below `MIN_CELL` |
| the analysis code and the commands run | credentials, salts, database dumps, or the licence document's personal data |

Derived artifacts may be published only if the licence allows redistribution
and a human has checked that no cell identifies a player. The check is
recorded in the review ledger row of the claim sheet.

## 6. How the code enforces it

`src/poker_claims_lab/fpdb.py` implements this contract and knows nothing
about real data: it validates rows and converts them into the shapes that
`spots.py` and `noninferiority.py` consume.

```python
from poker_claims_lab import fpdb
rows = fpdb.synthetic_export(seed=7)          # 180 synthetic decisions, two splits
fpdb.validate_rows(rows)                       # [] when the contract holds
decisions = fpdb.parse_rows(rows)              # typed rows, all checks passed
```

An invalid export raises `fpdb.ContractError` listing every problem at once,
each naming the row and the column. `python examples/fpdb_contract_demo.py`
shows the whole pipeline on synthetic data; **no number it prints is a
measurement of real players.**
