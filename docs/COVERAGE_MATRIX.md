# Test coverage and mutation matrix

This page records *how* the critical formulas are checked, not how many
lines the tests touch. Lines of code can be executed by a test that asserts
nothing, so the matrix links each formula to (1) an independent oracle, (2)
property tests and (3) mutants that the suite must kill.

Run the fast stage with the rest of CI:

```bash
python -m pytest -q            # includes tests/test_oracles.py, tests/test_properties.py
```

Run the mutation audit separately (about 10 s, not part of the default run):

```bash
python scripts/mutation_check.py            # every mutant
python scripts/mutation_check.py --list     # the catalogue
python scripts/mutation_check.py --only ev_bet_sign
```

## Why independent oracles

Expected values copied from the implementation prove only that the
implementation is stable. `tests/test_oracles.py` recomputes each quantity
another way:

| oracle | how it is independent |
| :-- | :-- |
| `ev_bet_oracle`, `ev_check_oracle` | the payoff is summed again in `Fraction` arithmetic straight from the definitions |
| `score5` / `equity_oracle` | own hand evaluator (categories 1–9, own tie-breaks), own deck enumeration, checked against a ladder of hands ordered by hand |
| `icm_oracle` | expected prize summed over all `n!` finishing orders with Harville weights |
| `kuhn_oracle_value` | game tree walked history by history; no closed-form value from `kuhn.py` |
| Kuhn saddle-point certificate | `max` over the 64 pure P1 replies `= v =` `min` over the 64 pure P2 replies, for the published equilibrium |
| `river_caller_guarantee` | enumerates the bettor's four pure strategies and the caller's two replies |
| `RiverGame` check | terminal payoffs recomputed by hand for a board where the winner is known, plus the CFR+ solution's value and zero exploitability |

## Risk-based matrix

Critical formulas, ranked by the damage a silent error would do. "Mutants"
lists the ids in `scripts/mutation_check.py`.

| formula | where | oracle test | property tests | regression tests | mutants |
| :-- | :-- | :-- | :-- | :-- | :-- |
| EV of a bet over a weighted range | `ev.ev_bet`, `ev.ev_check` | `test_ev_bet_matches_the_definition`, `test_ev_bet_called_and_gain_match_the_definition` | `test_scaling_range_weights_leaves_ev_unchanged`, `test_bet_never_loses_to_a_better_check_branch_when_villain_always_folds` | `tests/test_ev.py` | `ev_bet_sign`, `ev_weights_normalised`, `ev_value_gain` |
| Pot odds / required equity | `ev.required_equity`, `ev.ev_call` | `test_pot_odds_are_the_break_even_equity` | — | `tests/test_ev.py`, `tests/test_sheet_maths.py` | `ev_required_equity` |
| Pure-bluff break-even fold frequency | `ev.break_even_fold_frequency` | — | `test_a_pure_bluff_breaks_even_at_the_break_even_fold_frequency` | `tests/test_ev.py` | — |
| Showdown equity (exact and Monte Carlo) | `equity.equity` | `test_equity_matches_exhaustive_oracle_on_a_flop`, `test_equity_matches_oracle_on_a_turn_three_ways`, `test_equity_on_a_complete_board_is_decided_by_hand` | `test_equity_shares_sum_to_one`, `test_swapping_hands_swaps_equities`, `test_a_stronger_hand_has_more_equity` | `tests/test_equity.py`, `tests/test_sheet_maths.py` | `equity_tie_split`, `equity_straight_span` |
| Hand ranking (categories, wheel, kickers) | `equity.rank5`, `equity.best_hand` | `test_oracle_evaluator_agrees_with_hand_rankings`, `test_oracle_ladder_is_ordered_as_reasoned` | — | `tests/test_equity.py` | `equity_straight_span` |
| ICM equity (Harville) | `icm.icm_equity` | `test_icm_matches_enumeration_of_finishing_orders`, `test_icm_three_way_closed_form` | `test_icm_conserves_the_prize_pool`, `test_icm_is_scale_invariant_and_monotone_in_stack`, `test_icm_permuting_players_permutes_equities` | `tests/test_sheet_maths.py` | `icm_first_prize_only`, `icm_stack_normalisation` |
| ICM risk premium | `icm.risk_premium` | — (only the worked example) | — | `tests/test_models.py::test_icm_risk_premium`, `tests/test_sheet_maths.py::test_harville_worked_example` | `icm_risk_premium_numerator` |
| Kuhn game value, best responses, NashConv | `kuhn.value`, `kuhn.best_response_*`, `kuhn.exploitability` | `test_kuhn_pure_bounds_bracket_the_game_value`, `test_kuhn_equilibrium_is_a_certified_saddle_point`, `test_kuhn_best_responses_match_the_oracle`, `test_kuhn_tree_oracle_matches_production_value` | `test_best_response_dominates_every_pure_strategy`, `test_nashconv_is_non_negative_and_zero_only_at_equilibrium`, `test_zero_sum_holds_for_every_profile` | `tests/test_kuhn.py`, `tests/test_sheet_maths.py` | `kuhn_payoff_comparison`, `kuhn_fold_sign`, `kuhn_information_leak`, `kuhn_exploitability_scaling` |
| CFR regret updates | `cfr.KuhnCFR` | — (convergence is the observable) | `test_cfr_average_strategy_converges` | `tests/test_kuhn.py` | `cfr_player_sign` |
| MDF and bluff ratio | `river.minimum_defence_frequency`, `river.equilibrium_bluff_fraction` | `test_polarised_river_matches_the_closed_form` | `test_river_thresholds_are_in_range_and_indifferent` | `tests/test_guarantees.py` | `river_bluff_fraction`, `river_mdf` |
| One-street river subgame value | `subgame.RiverGame` | `test_river_subgame_matches_hand_computed_payoffs`, `test_river_subgame_solution_is_an_equilibrium` | `test_river_subgame_exploitability_is_non_negative`, `test_river_subgame_solver_returns_a_zero_exploitability_profile` | `tests/test_subgame.py` | `subgame_check_payoff` |
| Winrate standard error and intervals | `stats.standard_error`, `stats.sd_of_total` | — | `test_winrate_interval_is_symmetric_and_narrows_like_root_n`, `test_hands_for_margin_is_consistent_with_the_interval`, `test_z_scores_match_the_normal_table` | `tests/test_sheet_maths.py` | `stats_sd_normalisation` |
| Top-share of profits | `population.top_share_of_profits` | — | `test_zero_skill_population_properties` | `tests/test_sheet_maths.py` | `population_top_share` |
| Non-inferiority bounds and the margin test | `noninferiority.assess`, `noninferiority._build` | `test_toy_scenarios_match_the_sheet` | `test_type_one_error_at_the_non_inferiority_boundary` | `tests/test_noninferiority.py` | `noninferiority_bounds_swapped` |
| Cluster bootstrap interval for the top share | `spots.cluster_bootstrap_top_share` | `test_cluster_bootstrap_is_reproducible_and_matches_the_sheet` | `test_interval_covers_the_truth_on_well_estimated_strata`, `test_interval_coverage_with_cluster_correlation` | `tests/test_spots.py` | `bootstrap_interval_low` |

Every formula in this matrix has at least one mutant. The three added on
2026-12-09 close the gaps this page used to list: `icm.risk_premium`,
`spots.cluster_bootstrap_top_share` and `noninferiority.assess`, the last
two after issues #21 and #22 landed.

## Baseline mutation run

Environment: Python 3.13, `pytest 8`, macOS, 2026-12-09, commit `f852319` +
this change. 23 mutants, 21 killed, 2 survived (both classified as
equivalent), no invalid mutant.

| mutant | kind | result |
| :-- | :-- | :-- |
| `ev_bet_sign` | sign | killed |
| `ev_weights_normalised` | normalisation | killed |
| `ev_value_gain` | formula | killed |
| `ev_required_equity` | formula | killed |
| `river_bluff_fraction` | formula | killed |
| `river_mdf` | formula | killed |
| `kuhn_payoff_comparison` | comparison | killed |
| `kuhn_fold_sign` | sign | killed |
| `kuhn_information_leak` | information set | killed |
| `kuhn_exploitability_scaling` | normalisation | killed |
| `icm_first_prize_only` | formula | killed |
| `icm_stack_normalisation` | normalisation | killed |
| `equity_tie_split` | formula | killed |
| `equity_straight_span` | comparison | killed |
| `subgame_check_payoff` | sign | killed |
| `stats_sd_normalisation` | normalisation | killed |
| `cfr_player_sign` | sign | killed |
| `population_top_share` | normalisation | killed |
| `icm_risk_premium_numerator` | formula | killed |
| `noninferiority_bounds_swapped` | comparison | killed |
| `bootstrap_interval_low` | formula | killed |
| `kuhn_alpha_bound` | comparison | survived — equivalent |
| `subgame_docstring_typo` | formatting | survived — equivalent |

### Surviving mutants, classified

* `kuhn_alpha_bound` loosens the `alpha <= 1/3` guard by one part in 10¹¹.
  No test can see it because no caller depends on the difference, and the
  guard only rejects clearly invalid input. **Equivalent** (untestable by
  construction); removing the guard entirely *is* detected by
  `test_kuhn_rejects_invalid_inputs`.
* `subgame_docstring_typo` edits whitespace in a docstring table. **Equivalent**:
  no code path.

An equivalence claim is a burden of proof, not an excuse: a mutant that
changes any observable output and survives is a test gap and is listed as
`must_kill`, which makes `python scripts/mutation_check.py` exit non-zero.

## Limits of this matrix

* Passing every oracle and killing every mutant shows the formulas do what
  *this* matrix says. It cannot show that the model is the right model for
  real poker: that is what external validity (claim metadata) and empirical
  study are for.
* The equity evaluator oracle shares the *rules* of poker with the
  production evaluator (it must), but not its algorithm; the hand ladder and
  the exhaustive enumeration are the independent anchors.
* Property tests sample 10–50 random inputs with fixed seeds to stay under a
  second. Widening the sample is one command; it is not a different proof.
