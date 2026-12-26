"""Exact polar river equilibrium and prespecified synthetic response study."""
from fractions import Fraction as F
from math import log, sqrt
from random import Random
from .river import equilibrium_bluff_fraction, minimum_defence_frequency


def protocol():
    return dict(seed=2026122610, holdout_seed=2026122611, pot=10, bet=10,
                calls=[0.25, 0.5, 0.75], samples=[20, 100, 500],
                repetitions=50, holdout=200, alpha=0.05,
                types="equal prior value and air; caller holds bluff catcher",
                equilibrium="value bets 1, air bets 1/2, caller calls 1/2",
                conservative="retain equilibrium bluff frequency unless Hoeffding interval excludes 1/2")


def value(bluff, call):
    """Bettor utility in BB, centered on half the starting pot."""
    p = F(10)
    b = F(10)
    value_hand = (1 - call) * p / 2 + call * (p / 2 + b)
    air_bet = (1 - call) * p / 2 - call * (p / 2 + b)
    return (value_hand + (1 - bluff) * (-p / 2) + bluff * air_bet) / 2


def best_response(call):
    return F(int(call < F(1, 2)))


def residual(bluff, call):
    """Exact NashConv from legal unilateral deviations."""
    current = value(bluff, call)
    bettor = max(value(F(b), call) for b in (0, 1))
    caller = min(value(bluff, F(c)) for c in (0, 1))
    return dict(bettor_gain=bettor-current, caller_gain=current-caller,
                nash_conv=bettor-caller)


def run():
    cfg = protocol()
    results = []
    for q in cfg["calls"]:
        for n in cfg["samples"]:
            rows = {name: [] for name in ("equilibrium", "oracle", "estimated", "conservative")}
            for rep in range(cfg["repetitions"]):
                rng = Random(f'{cfg["seed"]}:{q}:{n}:{rep}')
                observed = sum(rng.random() < q for _ in range(n)) / n
                radius = sqrt(log(2 / cfg["alpha"]) / (2 * n))
                policies = dict(equilibrium=0.5, oracle=float(best_response(F(str(q)))),
                    estimated=float(observed < 0.5) if observed != 0.5 else 0.5,
                    conservative=1.0 if observed + radius < 0.5 else
                    0.0 if observed - radius > 0.5 else 0.5)
                for name, bluff in policies.items():
                    v = float(value(F(str(bluff)), F(str(q))))
                    base = float(value(F(1, 2), F(str(q))))
                    hold = Random(f'{cfg["holdout_seed"]}:{q}:{n}:{rep}:{name}')
                    observed_q = sum(hold.random() < q for _ in range(cfg["holdout"])) / cfg["holdout"]
                    held = float(value(F(str(bluff)), F(str(observed_q))))
                    optimum = float(value(best_response(F(str(q))), F(str(q))))
                    rows[name].append((v, v-base, max(0, base-v), optimum-v, held, abs(bluff-0.5)))
            policies = {name: dict(zip(
                ("ev", "incremental_ev", "downside", "regret", "heldout_ev", "bluff_frequency_change"),
                (sum(col)/len(col) for col in zip(*samples))))
                for name, samples in rows.items()}
            results.append(dict(call=q, calibration=n, policies=policies))
    return dict(protocol=cfg, equilibrium_residual={k: str(v) for k,v in residual(F(1,2),F(1,2)).items()},
                equilibrium_bluff_fraction=str(equilibrium_bluff_fraction(F(10), F(10))),
                equilibrium_call=str(minimum_defence_frequency(F(10), F(10))), results=results)
