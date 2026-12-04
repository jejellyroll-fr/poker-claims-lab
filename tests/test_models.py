"""River toy game, statistics, populations and ICM."""

import itertools

import pytest

from poker_claims_lab import icm, population, river, stats


# --- river (GTO-002) -------------------------------------------------------

def test_river_indifference():
    eq = river.equilibrium_bluff_fraction(1, 1)
    assert eq == pytest.approx(1 / 3)
    assert river.caller_ev(1, 1, eq) == pytest.approx(0)
    assert river.best_response(1, 1, eq) == "indifferent"
    assert river.bluff_ev(1, 1, 1 - river.minimum_defence_frequency(1, 1)) == pytest.approx(0)


@pytest.mark.parametrize("bluffs, action", [(0.1, "fold"), (0.2, "fold"), (0.45, "call"), (0.6, "call")])
def test_river_best_response(bluffs, action):
    assert river.best_response(1, 1, bluffs) == action


def test_river_mixing_loses_against_imbalanced_opponent():
    mdf = river.minimum_defence_frequency(1, 1)
    ev = river.caller_ev(1, 1, 0.1)
    assert max(ev, 0) - mdf * ev == pytest.approx(0.35)


# --- stats (STAT-002, STAT-003) ------------------------------------------

def test_z_score():
    assert stats.z_for_confidence(0.95) == pytest.approx(1.959964, abs=1e-6)


def test_sample_sizes():
    assert stats.hands_for_margin(100, 1) == 3_841_459
    assert stats.hands_for_margin(100, 10) == 38_415
    lo, hi = stats.winrate_interval(5, 100, 50_000)
    assert lo < 0 < hi


def test_variance_grows_with_volume():
    behind = [stats.prob_behind_expectation(100, n, 1000) for n in (10**4, 10**5, 10**6, 10**7)]
    assert behind == sorted(behind) and behind[-1] < 0.5
    losing = [stats.prob_losing(2, 100, n) for n in (10**4, 10**5, 10**6, 10**7)]
    assert losing == sorted(losing, reverse=True) and losing[-1] < 1e-6


# --- populations (STAT-001) ------------------------------------------------

def test_zero_skill_concentration_without_persistence():
    a = population.simulate_results(10_000, 50_000, 100, seed=1)
    b = population.simulate_results(10_000, 50_000, 100, seed=2)
    assert population.top_share_of_profits(a) > 0.6
    assert abs(population.persistence(a, b)) < 0.05


def test_skill_creates_persistence():
    rates = [10.0 if i < 2_000 else 0.0 for i in range(10_000)]
    a = population.simulate_results(10_000, 200_000, 100, rates, seed=3)
    b = population.simulate_results(10_000, 200_000, 100, rates, seed=4)
    assert population.persistence(a, b) > 0.3


def test_population_is_reproducible():
    assert population.simulate_results(5, 1000, 100, seed=9) == population.simulate_results(5, 1000, 100, seed=9)


# --- ICM (ICM-001) ---------------------------------------------------------

def brute_force_icm(stacks, payouts):
    """Malmuth-Harville by enumerating every finishing order."""
    n = len(stacks)
    prizes = list(payouts) + [0] * (n - len(payouts))
    out = [0.0] * n
    for order in itertools.permutations(range(n)):
        p, left = 1.0, list(range(n))
        for i in order:
            p *= stacks[i] / sum(stacks[j] for j in left)
            left.remove(i)
        for place, i in enumerate(order):
            out[i] += p * prizes[place]
    return out


@pytest.mark.parametrize(
    "stacks, payouts",
    [([5000, 3000, 2000], [50, 30, 20]), ([10, 20, 30, 40], [65, 35]), ([1, 1, 1, 1, 6], [50, 30, 20])],
)
def test_icm_matches_brute_force(stacks, payouts):
    assert icm.icm_equity(stacks, payouts) == pytest.approx(brute_force_icm(stacks, payouts))


def test_icm_properties():
    eq = icm.icm_equity([5000, 3000, 2000], [50, 30, 20])
    assert sum(eq) == pytest.approx(100)
    assert eq == pytest.approx([38.392857, 32.75, 28.857143])
    assert icm.icm_equity([5000, 3000, 2000], [100]) == pytest.approx([50, 30, 20])
    assert icm.icm_equity([7, 7, 7], [50, 30, 20]) == pytest.approx([100 / 3] * 3)


def test_icm_risk_premium():
    rp = icm.risk_premium([5000, 3000, 2000], [50, 30, 20], hero=1, villain=0)
    assert rp["icm_break_even"] == pytest.approx(0.607143, abs=1e-6)
    assert rp["if_lose"] == 20


def test_icm_rejects_busted_players():
    with pytest.raises(ValueError):
        icm.icm_equity([100, 0], [70, 30])
