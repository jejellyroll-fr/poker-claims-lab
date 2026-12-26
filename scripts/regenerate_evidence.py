"""Regenerate the canonical evidence file from the declared experiments.

Every number published in a claim sheet must come from an experiment declared
in ``results/manifest.toml``. This module holds the code of those experiments
(``REGISTRY``), runs them deterministically, and writes
``results/evidence.jsonl``: one JSON object per experiment, sorted by id, with
every output formatted at a fixed precision.

    python scripts/regenerate_evidence.py            # rewrite results/evidence.jsonl
    python scripts/regenerate_evidence.py --print    # print the values instead

``scripts/check_evidence.py`` regenerates in memory and diffs against the
committed file, so a number that drifts (or that someone edits by hand) fails
CI. Inputs come from the manifest: an experiment is a pure function of its
declared inputs, its seed and the library revision, never of the clock or the
environment.

Adding an experiment: add a ``[[experiment]]`` block to the manifest with the
metadata, inputs and outputs (with tolerances), then add its id to REGISTRY
with a function that returns exactly those output names.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import tomllib
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from poker_claims_lab import guarantees, icm, kuhn, population, stats  # noqa: E402
from poker_claims_lab.benchmarks import POLAR_RIVER, polar_closed_form, polar_summary  # noqa: E402
from poker_claims_lab.cfr import KuhnCFR  # noqa: E402
from poker_claims_lab.equity import equity, monte_carlo_stderr  # noqa: E402
from poker_claims_lab.ev import (  # noqa: E402
    Holding,
    ev_bet,
    ev_bet_called,
    ev_check,
    ev_check_showdown,
    mutual_profit_interval,
    value_bet_gain,
    villain_call_gain,
    villain_call_price,
)
from poker_claims_lab.noninferiority import (  # noqa: E402
    TOY_ALPHA,
    TOY_CEILING,
    TOY_MARGIN,
    TOY_SD,
    assess,
    n_per_set_for_power,
    power_non_inferiority,
    toy_scenarios,
)
from poker_claims_lab.river import equilibrium_bluff_fraction, minimum_defence_frequency  # noqa: E402
from poker_claims_lab.spots import (  # noqa: E402
    Spot,
    apparent_top_share_under_noise,
    band_verdict,
    cluster_bootstrap_top_share,
    signed_report,
    strata_for_share,
    top_share,
    toy_records,
)

MANIFEST = ROOT / "results" / "manifest.toml"
EVIDENCE = ROOT / "results" / "evidence.jsonl"

#: Significant digits written to results/evidence.jsonl. Fixed so that the
#: file is stable across runs; float noise beyond this is not published.
PRECISION = 12


def num(value: Any) -> Any:
    """Parse ``"100/3"`` as an exact Fraction, ``"0.7"`` as a float, ints as ints."""
    if isinstance(value, (int, float)):
        return value
    if isinstance(value, str):
        if "/" in value:
            from fractions import Fraction

            return Fraction(value)
        return float(value)
    raise TypeError(f"unsupported input {value!r}")


def canonical(value: Any) -> str:
    """Fixed-precision text of one output value (floats, ints, fractions, strings)."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str):
        return value
    if isinstance(value, int):
        return str(value)
    f = float(value)
    if not math.isfinite(f):
        return "undefined"
    return f"{f:.{PRECISION}g}"


# --------------------------------------------------------------------------
# Experiments
# --------------------------------------------------------------------------


def ev001_bad_price(i: dict) -> dict:
    villain = [
        Holding(0.5, equity_if_checked=0.0, equity_if_called=0.0, calls=True),
        Holding(0.5, equity_if_checked=1.0, equity_if_called=1.0, calls=False),
    ]
    check, bet = ev_check(i["pot"], villain), ev_bet(i["pot"], i["bet"], villain)
    return {
        "villain_call_price": villain_call_price(i["pot"], i["bet"]),
        "ev_check": check,
        "ev_bet": bet,
        "bet_costs_vs_check": check - bet,
    }


def ev002_protection(i: dict) -> dict:
    pot, bet = i["pot"], i["bet"]
    a = [
        Holding(i["a_call_weight"], equity_if_checked=i["a_call_equity"], equity_if_called=i["a_call_equity"], calls=True),
        Holding(1 - i["a_call_weight"], equity_if_checked=i["a_fold_equity"], equity_if_called=i["a_fold_equity"], calls=False),
    ]
    b = [
        Holding(i["b_call_weight"], equity_if_checked=i["b_call_equity"], equity_if_called=i["b_call_equity"], calls=True),
        Holding(1 - i["b_call_weight"], equity_if_checked=i["b_fold_equity"], equity_if_called=i["b_fold_equity"], calls=False),
    ]
    out = {}
    for name, villain in (("a", a), ("b", b)):
        check, betv = ev_check(pot, villain), ev_bet(pot, bet, villain)
        out[f"ev_check_{name}"] = check
        out[f"ev_bet_{name}"] = betv
        out[f"gain_{name}"] = betv - check
    return out


def ev003_mutual_profit(i: dict) -> dict:
    pot, bet, e = num(i["pot"]), num(i["bet"]), num(i["equity"])
    low, high = mutual_profit_interval(pot, bet)
    return {
        "villain_call_gain": villain_call_gain(e, pot, bet),
        "villain_call_price": villain_call_price(pot, bet),
        "ev_check": ev_check_showdown(e, pot),
        "ev_bet_called": ev_bet_called(e, pot, bet),
        "value_bet_gain": value_bet_gain(e, pot, bet),
        "mutual_profit_low": low,
        "mutual_profit_high": high,
    }


def eq001_flop(i: dict) -> dict:
    eq = equity([i["hero"], i["villain"]], i["board"])
    return {"equity_hero": eq[0], "equity_villain": eq[1]}


def eq001_preflop(i: dict) -> dict:
    eq = equity([i["hero"], i["villain"]], samples=i["samples"], seed=i["seed"])
    return {"equity_hero": eq[0], "half_width_95": 1.96 * monte_carlo_stderr(eq[0], i["samples"])}


def gto001_floor(i: dict) -> dict:
    eq1, _ = kuhn.equilibrium(0.0)
    always = kuhn.constant(kuhn.P2_INFOSETS, 1.0)
    br_value, br = kuhn.best_response_p1(always)
    return {
        "game_value": float(kuhn.GAME_VALUE),
        "equilibrium_vs_always": kuhn.value(eq1, always),
        "equilibrium_floor": guarantees.security_p1(eq1),
        "best_response_vs_always": br_value,
        "best_response_floor": guarantees.security_p1(br),
        "best_response_exploitability": kuhn.p1_exploitability(br),
    }


def gto002_cfr_floor(i: dict) -> dict:
    solver = KuhnCFR()
    out = {}
    for n in i["iterations"]:
        solver.run(n - solver.iterations)
        a1, a2 = solver.average()
        out[f"nashconv_{n}"] = guarantees.nash_conv(a1, a2)
        out[f"floor_{n}"] = guarantees.security_p1(a1)
        out[f"bound_{n}"] = guarantees.security_lower_bound_p1(a1, a2)
    return out


def gto002_abstraction(i: dict) -> dict:
    r = guarantees.abstraction_report()
    return {
        "abstract_guarantee": r.abstract_guarantee,
        "mapped_worst_case": r.mapped_worst_case,
        "full_game_value": r.full_game_value,
        "overstatement": r.overstatement,
        "loss_vs_full_equilibrium": r.loss_vs_full_equilibrium,
    }


def gto002_node_lock(i: dict) -> dict:
    action, rows = guarantees.node_lock_sensitivity(i["estimated_bluff_share"], i["true_bluff_shares"])
    out = {"locked_action": action}
    for row in rows:
        key = f"{row.true_bluff_share:.4f}".rstrip("0").rstrip(".")
        out[f"locked_{key}"] = row.locked
        out[f"equilibrium_{key}"] = row.equilibrium
    return out


def gto003_rounding(i: dict) -> dict:
    s1, s2 = kuhn.equilibrium(alpha=i["alpha"])

    def rounded(strategy, step):
        return {k: min(1.0, max(0.0, round(p / step) * step)) for k, p in strategy.items()}

    return {f"exploitability_{step:g}".replace(".", "_"): kuhn.p2_exploitability(rounded(s2, step))
            for step in i["steps"]}


def exp001_deviation(i: dict) -> dict:
    s1, s2 = kuhn.equilibrium(alpha=0.0)
    calls, folds = dict(s2), dict(s2)
    calls[(kuhn.Q, "b")], folds[(kuhn.Q, "b")] = 1.0, 0.0
    deviated = dict(s1)
    deviated[(kuhn.Q, "")] = i["bet_queen_probability"]
    alphas = {f"alpha_{a:g}".replace(".", "_"): kuhn.p1_exploitability(kuhn.equilibrium(a)[0]) for a in i["alphas"]}
    return {
        "queen_indifference_gap": kuhn.value(s1, calls) - kuhn.value(s1, folds),
        "deviated_p1_exploitability": kuhn.p1_exploitability(deviated),
        **alphas,
    }


def stat001_zero_skill(i: dict) -> dict:
    kwargs = dict(players=i["players"], hands=i["hands"], sd_bb100=i["sd_bb100"])
    first = population.simulate_results(seed=i["seed_a"], **kwargs)
    second = population.simulate_results(seed=i["seed_b"], **kwargs)
    from statistics import NormalDist

    z = NormalDist().inv_cdf(0.8)
    skill_var = i["skilled_share"] * (1 - i["skilled_share"]) * i["skilled_edge"] ** 2
    noise_var = i["sd_bb100"] ** 2 / (i["hands"] / 100)
    rates = [i["skilled_edge"] if k < int(i["players"] * i["skilled_share"]) else 0.0 for k in range(i["players"])]
    skilled_a = population.simulate_results(winrate_bb100=rates, seed=i["seed_a"] + 2, **kwargs)
    skilled_b = population.simulate_results(winrate_bb100=rates, seed=i["seed_b"] + 2, **kwargs)
    return {
        "top_share_zero_skill": population.top_share_of_profits(first),
        "persistence_zero_skill": population.persistence(first, second),
        "top_share_skilled": population.top_share_of_profits(skilled_a),
        "persistence_skilled": population.persistence(skilled_a, skilled_b),
        "top_share_closed_form": math.exp(-z * z / 2),
        "persistence_closed_form": skill_var / (skill_var + noise_var),
    }


def stat002_intervals(i: dict) -> dict:
    out = {}
    for hands in i["hands"]:
        _, high = stats.winrate_interval(0.0, i["sd_bb100"], hands)
        out[f"half_width_{hands}"] = high
    out["hands_for_1bb"] = stats.hands_for_margin(i["sd_bb100"], 1.0)
    return out


def stat003_long_run(i: dict) -> dict:
    out = {}
    for hands in i["hands"]:
        ev = i["winrate_bb100"] * hands / 100
        sd = stats.sd_of_total(i["sd_bb100"], hands)
        out[f"low_{hands}"] = ev - 1.96 * sd
        out[f"high_{hands}"] = ev + 1.96 * sd
    return out


def stat004_concentration(i: dict) -> dict:
    r = signed_report(i["concentrated"])
    out = {
        "net": r["net"],
        "positive_total": r["positive_total"],
        "top_share_positive": r["top_share_positive"],
    }
    for name, values in i["cases"].items():
        report = signed_report(values)
        out[f"{name}_top_share_positive"] = "undefined" if report["top_share_positive"] is None else report["top_share_positive"]
    return out


def stat004_bootstrap(i: dict) -> dict:
    means = i["stratum_means"]
    records = toy_records(means, clusters=i["clusters"], seed=i["seed"])
    sample = cluster_bootstrap_top_share(records, resamples=i["resamples"], seed=i["seed"])
    # An undefined interval is a real outcome (no positive mass, or too few
    # defined resamples): the experiment must then fail loudly rather than
    # compare `None` with a number.
    if not sample.defined:
        raise SystemExit(f"stat004-bootstrap: interval undefined ({sample.reason})")
    est, lo, hi = sample.estimate, sample.low, sample.high
    true_share = sum(sorted(means, reverse=True)[:2]) / sum(means)
    # Coarser taxonomy: the same decisions re-grouped in half as many strata.
    pairs = [(cluster, f"P{(int(stratum[1:]) - 1) % 5 + 1}", value) for cluster, stratum, value in records]
    coarse_sample = cluster_bootstrap_top_share(pairs, resamples=i["resamples"], seed=i["seed"])
    if not coarse_sample.defined:
        raise SystemExit(f"stat004-bootstrap: coarse interval undefined ({coarse_sample.reason})")
    coarse, coarse_lo, coarse_hi = coarse_sample.estimate, coarse_sample.low, coarse_sample.high
    grouped = [0.0] * 5
    for k, mean in enumerate(means):
        grouped[k % 5] += mean
    coarse_true = max(grouped) / sum(grouped)
    return {
        "top_share": est,
        "interval_low": lo,
        "interval_high": hi,
        "true_share": true_share,
        "band_verdict": band_verdict(lo, hi, tuple(i["band"])),
        "coarse_top_share": coarse,
        "coarse_interval_low": coarse_lo,
        "coarse_interval_high": coarse_hi,
        "coarse_true_share": coarse_true,
    }


def stat004_coverage(i: dict) -> dict:
    means = i["stratum_means"]
    true_share = sum(sorted(means, reverse=True)[:2]) / sum(means)
    hits = 0
    for seed in range(i["seeds"]):
        draw = cluster_bootstrap_top_share(
            toy_records(means, clusters=i["clusters"], seed=seed), resamples=i["resamples"], seed=seed
        )
        if not draw.defined:
            raise SystemExit(f"stat004-coverage: undefined interval at seed {seed} ({draw.reason})")
        hits += draw.low <= true_share <= draw.high
    return {"hits": hits, "seeds": i["seeds"], "coverage": hits / i["seeds"]}


def stat005_priority(i: dict) -> dict:
    strata = [Spot(*row) for row in i["strata"]]
    impacts = [s.impact_bb100 for s in strata]
    total = sum(impacts)
    frequent = sorted(strata, key=lambda s: s.frequency_per_100, reverse=True)[:2]
    pairs = [impacts[k] + impacts[k + 1] for k in range(0, len(impacts), 2)]
    return {
        "total_loss": total,
        "top_share_20": top_share(impacts, 0.2),
        "strata_for_80": strata_for_share(impacts, 0.8),
        "top2_frequent_share": sum(s.impact_bb100 for s in frequent) / total,
        "coarse_top_share_20": top_share(pairs, 0.2),
        "priority_common": strata[0].priority,
        "priority_rare": strata[1].priority,
    }


def stat005_noise(i: dict) -> dict:
    return {
        f"top_share_{n}": apparent_top_share_under_noise(strata=i["strata"], n=n, seed=i["seed"])
        for n in i["decisions"]
    }


def gto002_multiplayer(i: dict) -> dict:
    profiles = [tuple(p) for p in i["profiles"]]
    value, probability = guarantees.security_vs_coalition(0)
    out = {"pure_equilibria": " ".join("".join(p) for p in guarantees.pure_nash_equilibria())}
    for profile in profiles:
        payoffs = guarantees.odd_one_out_payoffs(profile)
        out[f"payoffs_{''.join(profile)}"] = f"{payoffs[0]}/{payoffs[1]}/{payoffs[2]}"
    out["security_vs_coalition"] = value
    out["security_mix"] = probability
    return out


def heur001_scenarios(i: dict) -> dict:
    out = {}
    for name, (dev, hold) in toy_scenarios(seed=i["seed"]).items():
        a = assess(dev, hold, TOY_MARGIN, TOY_CEILING, TOY_ALPHA)
        key = name.split()[0].replace(".", "").replace("a", "").replace("b", "") or "x"
        out[f"{key}_degradation"] = a.degradation
        out[f"{key}_upper"] = a.upper
        out[f"{key}_verdict"] = a.verdict
    out["power_310"] = power_non_inferiority(TOY_SD, 310, TOY_MARGIN)
    out["n_per_set_80"] = n_per_set_for_power(TOY_SD, TOY_MARGIN)
    return out


def icm001_example(i: dict) -> dict:
    stacks, payouts = i["stacks"], i["payouts"]
    money = icm.icm_equity(stacks, payouts)
    rp = icm.risk_premium(stacks, payouts, hero=i["hero"], villain=i["villain"])
    out = {f"equity_player_{k}": v for k, v in enumerate(money)}
    out.update(
        {
            "risk_premium_equity_now": rp["equity_now"],
            "risk_premium_if_win": rp["if_win"],
            "risk_premium_if_lose": rp["if_lose"],
            "icm_break_even": rp["icm_break_even"],
            "chip_ev_break_even": rp["chip_ev_break_even"],
        }
    )
    for k, value in enumerate(icm.icm_equity(stacks, [sum(payouts)])):
        out[f"winner_take_all_{k}"] = value
    return out


def complex001_edge(i: dict) -> dict:
    eq1, eq2 = kuhn.equilibrium(0.0)
    opponents = {
        "always": kuhn.constant(kuhn.P2_INFOSETS, 1.0),
        "never_bluffs": {
            (kuhn.J, "b"): 0.0, (kuhn.J, "c"): 0.0,
            (kuhn.Q, "b"): 0.0, (kuhn.Q, "c"): 0.0,
            (kuhn.K, "b"): 1.0, (kuhn.K, "c"): 1.0,
        },
        "equilibrium": eq2,
    }
    out = {"n_infosets": len(kuhn.P1_INFOSETS) + len(kuhn.P2_INFOSETS)}
    for name, s2 in opponents.items():
        gto = kuhn.value(eq1, s2)
        br, _ = kuhn.best_response_p1(s2)
        out[f"gto_vs_{name}"] = gto
        out[f"gap_vs_{name}"] = br - gto
    return out


def river_cfr(i: dict) -> dict:
    game = POLAR_RIVER(i["pot"], i["bet"])
    closed = polar_closed_form(i["pot"], i["bet"])
    bet_probs, call_probs = game.solve(i["iterations"])
    summary = polar_summary(game, bet_probs, call_probs)
    return {
        "closed_bluff_combos": closed["bluff_combos"],
        "closed_call_frequency": closed["call_frequency"],
        "bluff_combos": summary["bluff_combos"],
        "call_frequency": summary["call_frequency"],
        "exploitability": summary["exploitability"],
        "bluff_share": equilibrium_bluff_fraction(i["pot"], i["bet"]),
        "mdf": minimum_defence_frequency(i["pot"], i["bet"]),
    }


def exp002_multistreet(i: dict) -> dict:
    from poker_claims_lab.multistreet import published_outputs
    from poker_claims_lab.opponent_robustness import (
        SCENARIOS, best_policy, policy_value, private_composition_control,
    )
    out = published_outputs()
    scenario = SCENARIOS[0]
    out["fixed_always_bluff"] = policy_value(scenario, "fixed", (1, 1))
    out["fixed_observable_bluff"] = policy_value(scenario, "fixed", best_policy(scenario, "fixed"))
    private = private_composition_control()
    out["private_weak_check"] = private["weak"]["check"]
    out["private_weak_bet"] = private["weak"]["bet"]
    out["private_strong_bet"] = private["strong"]["bet"]
    return out


def exp002_learning(i: dict) -> dict:
    from poker_claims_lab.opponent_robustness import learning_experiment
    return {"learning_expected_ev": learning_experiment()["policies"]["learning"]["expected_ev_per_hand"]}


def exp002_polar_exact(i: dict) -> dict:
    from fractions import Fraction as F
    from poker_claims_lab.polar_benchmark import value, residual
    return {"equilibrium_value": value(F(1, 2), F(1, 2)),
            "nash_conv": residual(F(1, 2), F(1, 2))["nash_conv"],
            "under_call_response": value(F(1), F(1, 4)),
            "over_call_response": value(F(0), F(3, 4))}


def exp002_polar_sample(i: dict) -> dict:
    from poker_claims_lab.polar_benchmark import run
    row = run()["results"][0]["policies"]
    return {"estimated_ev": row["estimated"]["ev"],
            "conservative_ev": row["conservative"]["ev"],
            "estimated_regret": row["estimated"]["regret"]}


REGISTRY: dict[str, Callable[[dict], dict]] = {
    "exp002-polar-exact": exp002_polar_exact,
    "exp002-polar-sample": exp002_polar_sample,
    "exp002-learning": exp002_learning,
    "exp002-multistreet": exp002_multistreet,
    "ev001-bad-price": ev001_bad_price,
    "ev002-protection": ev002_protection,
    "ev003-mutual-profit": ev003_mutual_profit,
    "eq001-flop-equity": eq001_flop,
    "eq001-preflop-monte-carlo": eq001_preflop,
    "gto001-floor-not-ceiling": gto001_floor,
    "gto002-cfr-floor": gto002_cfr_floor,
    "gto002-abstraction": gto002_abstraction,
    "gto002-node-lock": gto002_node_lock,
    "gto003-rounding": gto003_rounding,
    "exp001-deviation": exp001_deviation,
    "stat001-zero-skill": stat001_zero_skill,
    "stat002-intervals": stat002_intervals,
    "stat003-long-run": stat003_long_run,
    "stat004-concentration": stat004_concentration,
    "stat004-bootstrap": stat004_bootstrap,
    "stat004-coverage": stat004_coverage,
    "stat005-priority": stat005_priority,
    "stat005-noise": stat005_noise,
    "gto002-multiplayer": gto002_multiplayer,
    "heur001-scenarios": heur001_scenarios,
    "icm001-example": icm001_example,
    "complex001-edge": complex001_edge,
    "river-cfr-convergence": river_cfr,
}


# --------------------------------------------------------------------------
# Manifest, execution, serialisation
# --------------------------------------------------------------------------


def load_manifest(path: Path | None = None) -> dict:
    path = path or MANIFEST
    return tomllib.loads(path.read_text(encoding="utf-8"))


def run_experiment(experiment: dict) -> dict[str, str]:
    """Run one declared experiment; output names must match the declaration."""
    exp_id = experiment["id"]
    if exp_id not in REGISTRY:
        raise KeyError(f"{exp_id}: declared in the manifest but missing from scripts.regenerate_evidence.REGISTRY")
    computed = REGISTRY[exp_id](experiment.get("inputs", {}))
    declared = [o["name"] for o in experiment.get("outputs", [])]
    missing = sorted(set(declared) - set(computed))
    extra = sorted(set(computed) - set(declared))
    if missing or extra:
        raise ValueError(f"{exp_id}: computed outputs not declared {missing}, declared but not computed {extra}")
    return {name: canonical(computed[name]) for name in declared}


def run_all(manifest: dict | None = None) -> list[dict]:
    manifest = manifest or load_manifest()
    rows = []
    for experiment in manifest.get("experiment", []):
        rows.append(
            {
                "id": experiment["id"],
                "kind": experiment["kind"],
                "claims": sorted(experiment["claims"]),
                "seed": experiment.get("seed", 0),
                "outputs": run_experiment(experiment),
            }
        )
    return sorted(rows, key=lambda r: r["id"])


def serialise(rows: list[dict]) -> str:
    return "".join(
        json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(", ", ": ")) + "\n" for row in rows
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--print", dest="print_only", action="store_true", help="print instead of writing")
    args = parser.parse_args(argv)
    text = serialise(run_all())
    if args.print_only:
        sys.stdout.write(text)
        return 0
    EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
    EVIDENCE.write_text(text, encoding="utf-8")
    print(f"wrote {EVIDENCE.relative_to(ROOT)} ({len(text.splitlines())} experiments)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
