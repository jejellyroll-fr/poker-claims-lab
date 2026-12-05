"""STAT-005: spot frequency is not recoverable EV, and neither is study priority.

1. The counter-example from the claim sheet: a common spot that costs little
   each time against a rare spot that costs a lot.
2. Study priority needs two more assumptions (recoverable share, study time),
   which can flip the ranking again.
3. Concentration of loss across 10 synthetic strata: computed, not assumed,
   and sensitive to how spots are grouped.
4. Estimation noise makes equal strata look concentrated.
All numbers are synthetic illustrations, not measurements of real players.
"""

from poker_claims_lab.spots import Spot, apparent_top_share_under_noise, rank, strata_for_share, top_share

print("1. Frequency versus impact")
common = Spot("common spot", frequency_per_100=20, loss_per_occurrence=0.1, recoverable_fraction=0.8, study_hours=2)
rare = Spot("rare spot", frequency_per_100=0.5, loss_per_occurrence=8.0, recoverable_fraction=0.5, study_hours=10)
for s in (common, rare):
    print(f"   {s.name:<12} {s.frequency_per_100:>5} per 100 hands x {s.loss_per_occurrence:>4} bb = {s.impact_bb100:.1f} bb/100")
print(f"   ranked by frequency: {rank([common, rare], lambda s: s.frequency_per_100)}")
print(f"   ranked by impact:    {rank([common, rare], lambda s: s.impact_bb100)}")

print("\n2. Study priority = impact x recoverable share / study hours (assumptions)")
for s in (common, rare):
    print(f"   {s.name:<12} {s.impact_bb100:.1f} x {s.recoverable_fraction} / {s.study_hours} h = {s.priority:.2f} bb/100 per hour")
print(f"   ranked by priority:  {rank([common, rare], lambda s: s.priority)}")

print("\n3. Concentration of avoidable loss over 10 synthetic strata")
strata = [
    Spot("S1", 12, 0.05), Spot("S2", 10, 0.08), Spot("S3", 9, 0.02), Spot("S4", 3, 0.30), Spot("S5", 2, 0.60),
    Spot("S6", 4, 0.15), Spot("S7", 0.6, 1.5), Spot("S8", 5, 0.04), Spot("S9", 1, 0.40), Spot("S10", 0.4, 2.0),
]
impacts = [s.impact_bb100 for s in strata]
total = sum(impacts)
print(f"   total avoidable loss {total:.2f} bb/100")
for s in sorted(strata, key=lambda s: s.impact_bb100, reverse=True):
    print(f"   {s.name:<4} {s.frequency_per_100:>5} /100 x {s.loss_per_occurrence:>4} bb = {s.impact_bb100:.2f} bb/100 ({s.impact_bb100 / total:.0%})")
print(f"   top 20 % of strata by impact carry {top_share(impacts, 0.2):.0%} of the loss")
print(f"   80 % of the loss needs the top {strata_for_share(impacts, 0.8):.0%} of strata")
frequent = sorted(strata, key=lambda s: s.frequency_per_100, reverse=True)[:2]
print(f"   the 2 most frequent strata ({', '.join(s.name for s in frequent)}) carry "
      f"{sum(s.impact_bb100 for s in frequent) / total:.0%} of the loss")
pairs = [strata[i].impact_bb100 + strata[i + 1].impact_bb100 for i in range(0, 10, 2)]
print(f"   grouped into 5 strata (S1+S2, S3+S4, ...): top 20 % carry {top_share(pairs, 0.2):.0%}")

print("\n4. Noise: 20 strata with the SAME true loss (1 bb/100 each), estimated from n decisions")
for n in (10, 100, 10_000):
    print(f"   n = {n:>6}: apparent top-20 % share {apparent_top_share_under_noise(n=n):.0%} (true 20 %)")
