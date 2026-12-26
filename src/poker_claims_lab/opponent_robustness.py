"""Prespecified synthetic decision experiments for EXP-002.

All values are incremental BB. Each public texture is a legal information
set. Outcomes are hidden until after the action. The profiles are invented,
not estimates of human play. One decision per opportunity, no future betting.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from math import log, sqrt
from random import Random
from statistics import mean, stdev


@dataclass(frozen=True)
class Scenario:
    name: str
    outcomes: tuple[str, str, str]
    passive: tuple[float, float, float]
    active: tuple[float, float, float]


def betting(name, equity):
    # A pot-sized bet of 10 into 10; fold wins 10, a raise is folded to.
    return Scenario(name, ("fold", "call", "raise"),
                    tuple(10 * e for e in equity),
                    (10.0, 30 * equity[1] - 10, -10.0))


SCENARIOS = (
    betting("bluff", (0.0, 0.0, 0.0)),
    betting("thin_value", (0.85, 0.62, 0.25)),
    betting("check_range_attack", (0.45, 0.40, 0.15)),
    betting("cbet", (0.50, 0.35, 0.20)),
    Scenario("vs_check_raise", ("bluff", "value", "draw"),
             (0.0, 0.0, 0.0), (28.0, -8.0, 4.0)),
)

# Each pair is the distribution at public textures T1 and T2.
# For check-raise responses the coordinates mean bluff/value/draw.
# Other scenarios use fold/call/raise.
PROFILES = {
    "reference": ((0.50, 0.40, 0.10), (0.50, 0.40, 0.10)),
    "underdefend": ((0.75, 0.20, 0.05), (0.85, 0.12, 0.03)),
    "overdefend": ((0.25, 0.60, 0.15), (0.35, 0.50, 0.15)),
    "fixed": ((0.40, 0.50, 0.10), (0.90, 0.08, 0.02)),
    "partial": ((0.40, 0.50, 0.10), (0.50, 0.40, 0.10)),
    "adaptive": ((0.70, 0.24, 0.06), (0.80, 0.16, 0.04)),
}
WEIGHTS = (0.2, 0.8)
SAMPLE_SIZES = (20, 100, 500)  # opportunities per texture
CALIBRATION_SEED = 2026122607
VALIDATION_SEED = 2026122608
REPLICATES = 50
HOLDOUT_PER_TEXTURE = 200
ALPHA = 0.05
DRIFT = 0.15


def protocol():
    """Serializable specification, fixed before running the held-out study."""
    from dataclasses import asdict
    return {
        "version": 1,
        "scenarios": [asdict(s) for s in SCENARIOS],
        "profiles": PROFILES,
        "texture_weights": WEIGHTS,
        "sample_sizes_per_texture": SAMPLE_SIZES,
        "calibration_seed": CALIBRATION_SEED,
        "validation_seed": VALIDATION_SEED,
        "replicates": REPLICATES,
        "heldout_per_texture": HOLDOUT_PER_TEXTURE,
        "alpha": ALPHA,
        "drift": DRIFT,
        "drift_rule": "move min(drift, first-outcome mass) to second outcome",
        "adaptive_rule": "move min(0.15 * weighted aggression, first mass) to second outcome",
        "reference": "best action against reference profile; not a Nash claim",
        "conservative": "choose active only if estimated advantage exceeds a two-texture Hoeffding bound",
        "sampling": "independent synthetic categorical draws at each public texture",
        "uncertainty": "standard error of independent held-out replicate values",
        "downside": "positive part of reference EV minus policy EV under each policy's induced opponent",
        "regret": "maximum over four legal deterministic texture policies minus policy EV",
    }


def shift(distribution, amount):
    """Move mass from outcome 0 to outcome 1 without creating negative mass."""
    p = tuple(distribution)
    change = min(max(amount, 0.0), p[0])
    return p[0] - change, p[1] + change, p[2]


def probabilities(profile, policy, drift=False):
    """Distribution at each texture under a predeclared opponent response."""
    base = PROFILES[profile]
    aggression = sum(w * a for w, a in zip(WEIGHTS, policy))
    adaptation = DRIFT * aggression if profile == "adaptive" else 0.0
    return tuple(shift(p, adaptation + (DRIFT if drift else 0)) for p in base)


def expectation(payoffs, probs):
    return sum(x * p for x, p in zip(payoffs, probs))


def policy_value(scenario, profile, policy, drift=False):
    probs = probabilities(profile, policy, drift)
    return sum(w * expectation(scenario.active if a else scenario.passive, p)
               for w, a, p in zip(WEIGHTS, policy, probs))


def best_policy(scenario, profile, drift=False):
    """Enumerate the four legal deterministic public-texture policies.

    With adaptation this is a commitment optimum in the declared response
    model, not a Nash equilibrium or a best response to a fixed strategy.
    """
    return max(product((0, 1), repeat=2),
               key=lambda a: policy_value(scenario, profile, a, drift))


def _counts(rng, n, probs):
    counts = [0, 0, 0]
    for _ in range(n):
        u = rng.random()
        counts[0 if u < probs[0] else 1 if u < probs[0] + probs[1] else 2] += 1
    return tuple(count / n for count in counts)


def estimated_policy(scenario, observations, n, conservative=False):
    if n <= 0:
        raise ValueError("calibration needs positive opportunities per texture")
    differences = tuple(a - p for a, p in zip(scenario.active, scenario.passive))
    # Union bound for two public textures; observations are bounded by the
    # smallest and largest outcome-specific advantages in this scenario.
    penalty = ((max(differences) - min(differences)) *
               sqrt(log(4 / ALPHA) / (2 * n))) if conservative else 0.0
    return tuple(int(expectation(differences, p) > penalty) for p in observations)


def texture_control(weights=(0.2, 0.8), folds=(0.4, 0.9)):
    """Bluff-only reference with optional hidden texture or zero opportunities.

    Weights are unnormalised opportunity masses. Zero total is undefined.
    """
    if len(weights) != 2 or len(folds) != 2 or any(w < 0 for w in weights):
        raise ValueError("two nonnegative masses required")
    if any(not 0 <= f <= 1 for f in folds):
        raise ValueError("fold probability outside [0, 1]")
    total = sum(weights)
    if not total:
        return None
    w = tuple(x / total for x in weights)
    values = tuple(20 * f - 10 for f in folds)
    always = sum(a * b for a, b in zip(w, values))
    observable = sum(a * max(0, b) for a, b in zip(w, values))
    hidden = max(0, always)
    return dict(weights=w, conditional_bluff=values, always_bluff=always,
                observable=observable, hidden=hidden,
                conditioning_gain=observable - hidden)


def private_composition_control():
    """Same board, hero and weighted private range, with different call policies.

    QQ beats JJ and loses to AA on the complete board. Each policy folds
    80% in aggregate. The exact showdown evaluator checks card compatibility.
    """
    from .equity import equity
    from .ev import Holding, ev_bet, ev_check
    board = ("As", "Kd", "7c", "4h", "2s")
    hero, strong, weak = ("Qc", "Qd"), ("Ac", "Ah"), ("Jc", "Jd")
    vs_strong = equity((hero, strong), board)[0]
    vs_weak = equity((hero, weak), board)[0]
    policies = {
        "weak": (Holding(0.8, vs_weak, vs_weak, False),
                 Holding(0.2, vs_strong, vs_strong, True)),
        "strong": (Holding(0.2, vs_strong, vs_strong, False),
                   Holding(0.6, vs_weak, vs_weak, False),
                   Holding(0.2, vs_weak, vs_weak, True)),
    }
    out = {}
    for label, holdings in policies.items():
        check = ev_check(10, holdings)
        bet = ev_bet(10, 10, holdings)
        out[label] = dict(fold=0.8, check=check, bet=bet,
                          action="bet" if bet > check else "check")
    return out


def run_experiment():
    """Run seeded calibration and held-out evaluation of the frozen design."""
    results = []
    for si, scenario in enumerate(SCENARIOS):
        reference = best_policy(scenario, "reference")
        for pi, profile in enumerate(PROFILES):
            # Calibration uses the opponent response to the reference policy.
            calibration_probs = probabilities(profile, reference)
            for n in SAMPLE_SIZES:
                for drift in (False, True):
                    oracle = best_policy(scenario, profile, drift)
                    accum = {k: [] for k in ("reference", "oracle", "estimated", "conservative")}
                    for rep in range(REPLICATES):
                        cal = Random(f"{CALIBRATION_SEED}:{si}:{pi}:{n}:{rep}")
                        observations = tuple(_counts(cal, n, p) for p in calibration_probs)
                        policies = dict(reference=reference, oracle=oracle,
                            estimated=estimated_policy(scenario, observations, n),
                            conservative=estimated_policy(scenario, observations, n, True))
                        ref_value = policy_value(scenario, profile, reference, drift)
                        optimal_value = policy_value(scenario, profile, oracle, drift)
                        for name, policy in policies.items():
                            value = policy_value(scenario, profile, policy, drift)
                            # Each policy faces its induced opponent in the holdout.
                            hold = Random(f"{VALIDATION_SEED}:{si}:{pi}:{n}:{rep}:{int(drift)}:{name}")
                            probs = probabilities(profile, policy, drift)
                            observed = tuple(_counts(hold, HOLDOUT_PER_TEXTURE, p) for p in probs)
                            sample_value = sum(w * expectation(
                                scenario.active if a else scenario.passive, p)
                                for w, a, p in zip(WEIGHTS, policy, observed))
                            changed = sum(w for w, a, b in zip(WEIGHTS, policy, reference) if a != b)
                            accum[name].append((value, value - ref_value,
                                max(0.0, ref_value - value), optimal_value - value,
                                changed, sample_value, float(value < ref_value - 1e-12)))
                    stats = {}
                    for name, samples in accum.items():
                        columns = list(zip(*samples))
                        stats[name] = {
                            "ev": mean(columns[0]),
                            "incremental_ev": mean(columns[1]),
                            "downside": mean(columns[2]),
                            "regret": mean(columns[3]),
                            "decision_change_rate": mean(columns[4]),
                            "heldout_ev": mean(columns[5]),
                            "heldout_standard_error": stdev(columns[5]) / sqrt(REPLICATES),
                            "loss_frequency": mean(columns[6]),
                        }
                    results.append(dict(scenario=scenario.name, profile=profile,
                        calibration_per_texture=n, drift=drift, reference_policy=reference,
                        oracle_policy=oracle, policies=stats))
    return dict(protocol=protocol(), units="incremental BB", results=results,
                texture_controls={
                    "uniform": texture_control(folds=(0.8, 0.8)),
                    "heterogeneous": texture_control(),
                    "reversed": texture_control((0.8, 0.2)),
                    "equal": texture_control((0.5, 0.5)),
                    "tie": texture_control(folds=(0.5, 0.5)),
                    "zero_reach": texture_control((0, 0)),
                }, private_composition=private_composition_control(), exposure=exposure_control())


def response_probabilities(fold, raise_):
    """Complete a fold/raise specification with the remaining call mass."""
    if not (0 <= fold <= 1 and 0 <= raise_ <= 1 and fold + raise_ <= 1):
        raise ValueError("fold and raise must be compatible probabilities")
    return fold, 1 - fold - raise_, raise_


def exposure_control(arrival=(0.5, 0.5), opportunities=(0.5, 1.0),
                     bets=(0.2, 0.8), folds=(0.4, 0.9)):
    """Distinguish arrival, opportunity, and observed-bet selection.

    A conditional distribution or frequency is undefined when its
    conditioning event has zero probability. None denotes that case.
    """
    if any(len(x) != 2 for x in (arrival, opportunities, bets, folds)):
        raise ValueError("two textures required")
    if any(not 0 <= p <= 1 for x in (arrival, opportunities, bets, folds) for p in x):
        raise ValueError("invalid probability")
    if abs(sum(arrival) - 1) > 1e-12:
        raise ValueError("arrival probabilities must sum to one")
    opp = tuple(a * o for a, o in zip(arrival, opportunities))
    observed = tuple(o * b for o, b in zip(opp, bets))
    def normalize(mass):
        total = sum(mass)
        return tuple(x / total for x in mass) if total else None
    observed_conditional = normalize(observed)
    return dict(arrival=arrival, opportunity=normalize(opp),
                observed_bet=observed_conditional,
                observed_fold=expectation(folds, observed_conditional)
                if observed_conditional is not None else None,
                opportunity_mass=sum(opp), bet_mass=sum(observed))


def learning_protocol():
    """Separate prospective sequential simulation specification."""
    return dict(version=1, seed=2026122609, hands=1000, repetitions=30,
                base_fold=0.8, adaptation=0.3, exploration=0.1,
                prior_fold=1, prior_call=1, pot=10, bet=10,
                observation="fold/call observed only after a bet",
                response="fold probability = base_fold - adaptation * prior bet fraction",
                decision="epsilon exploration, otherwise bet if posterior mean fold > 0.5",
                comparison="always bet and never bet, each with its own induced opponent",
                limitation="myopic learning policy, no claim of equilibrium or optimal control")


def learning_experiment():
    """Evaluate the separately specified history-dependent synthetic model."""
    cfg = learning_protocol()
    result = {}
    for policy in ("learning", "always_bet", "never_bet"):
        runs = []
        for rep in range(cfg["repetitions"]):
            rng = Random(f'{cfg["seed"]}:{rep}')
            bets = folds = calls = 0
            expected = realized = 0.0
            for t in range(cfg["hands"]):
                # The opponent and learner use only previous observations.
                fold_p = cfg["base_fold"] - cfg["adaptation"] * (bets / t if t else 0)
                posterior = (folds + cfg["prior_fold"]) / (
                    folds + calls + cfg["prior_fold"] + cfg["prior_call"])
                explore, action_draw, outcome = rng.random(), rng.random(), rng.random()
                if policy == "learning":
                    bet = action_draw < 0.5 if explore < cfg["exploration"] else posterior > 0.5
                else:
                    bet = policy == "always_bet"
                if bet:
                    expected += (cfg["pot"] + cfg["bet"]) * fold_p - cfg["bet"]
                    bets += 1
                    if outcome < fold_p:
                        folds += 1
                        realized += cfg["pot"]
                    else:
                        calls += 1
                        realized -= cfg["bet"]
            runs.append((expected / cfg["hands"], realized / cfg["hands"],
                         bets / cfg["hands"], folds + calls))
        cols = list(zip(*runs))
        result[policy] = dict(expected_ev_per_hand=mean(cols[0]),
                              realized_ev_per_hand=mean(cols[1]),
                              realized_standard_error=stdev(cols[1]) / sqrt(len(runs)),
                              bet_frequency=mean(cols[2]),
                              observed_opportunities=mean(cols[3]))
    return dict(protocol=cfg, policies=result, units="incremental BB per hand")
