"""STAT-001: a "Pareto" concentration of profits appears with zero skill.

10,000 players, nobody has an edge, 50,000 hands each, sd 100 bb/100.
Concentration of profits is high anyway; persistence between two disjoint
periods is what separates skill from luck (Potter van Loon et al., 2015).
"""

from poker_claims_lab import population

kwargs = dict(players=10_000, hands=50_000, sd_bb100=100.0)
first = population.simulate_results(seed=1, **kwargs)
second = population.simulate_results(seed=2, **kwargs)

print(f"top 20 % of players earn {population.top_share_of_profits(first):.0%} of all profits (zero skill)")
print(f"persistence between periods: r = {population.persistence(first, second):+.3f}")

# Same population, but 10 % of players have a real +5 bb/100 edge.
rates = [5.0 if i < 1_000 else 0.0 for i in range(10_000)]
first = population.simulate_results(winrate_bb100=rates, seed=3, **kwargs)
second = population.simulate_results(winrate_bb100=rates, seed=4, **kwargs)
print(f"\nwith 10 % skilled players: top 20 % earn {population.top_share_of_profits(first):.0%}, "
      f"persistence r = {population.persistence(first, second):+.3f}")
