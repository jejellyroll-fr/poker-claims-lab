"""Check a solver's output exactly, instead of trusting what it reports about itself.

Reference game: river, board As 7d 4c 2h Ks, pot 10, bet 10. The bettor holds
3 combos of trip aces and 6 missed hands; the caller holds 3 combos of top
pair. The closed form (river.py) says: bet all value, bluff with 1.5 combos
of air (bluffs = 1/3 of bets), call 50 %.

1. poker-claims-lab's own CFR+ on the exact game.
2. poker-eval's sampled MCCFR (pe-preflop-solve): the strategies it returned,
   stored in data/pokereval/, re-checked exactly, next to the exploitability
   poker-eval reports with its default (sampled) and exact (--br-mode exact)
   best response. If POKER_EVAL_TOOLS points to poker-eval's tools folder,
   one more run is done live.
"""

from pathlib import Path

from poker_claims_lab.backends import pokereval_solver as S
from poker_claims_lab.benchmarks import POLAR_RIVER, polar_closed_form, polar_summary

DATA = Path(__file__).resolve().parents[1] / "data" / "pokereval"

game = POLAR_RIVER()
target = polar_closed_form()
print(f"closed form: bluff combos {target['bluff_combos']:.3f}, call frequency {target['call_frequency']:.3f}\n")

bet, call = game.solve(2000)
s = polar_summary(game, bet, call)
print(f"poker-claims-lab CFR+ (2,000 it.): bluff combos {s['bluff_combos']:.3f}, "
      f"call {s['call_frequency']:.3f}, exact exploitability {s['exploitability']:.5f} chips/hand\n")

print("poker-eval pe-preflop-solve, re-checked exactly (chips/hand).")
print("poker-eval reports the NashConv (sum of both gains): halved here to compare.")
print(f"{'run':<32}{'bluffs':>8}{'call':>8}{'exact expl.':>13}{'reported/2':>12}  br_mode")


def show(name, report):
    b, c = S.strategies_for(game, report)
    s = polar_summary(game, b, c)
    print(f"{name:<32}{s['bluff_combos']:>8.3f}{s['call_frequency']:>8.3f}"
          f"{s['exploitability']:>13.4f}{report.reported_exploitability / 2:>12.4f}  {report.br_mode}")


for path in sorted(DATA.glob("polar_river_*.txt"), key=lambda p: (int(p.stem.split("_it")[1].split("_")[0]), p.stem)):
    show(path.stem.replace("polar_river_", "stored "), S.parse_report(path.read_text(encoding="utf-8")))

if S.find_solver():
    report, _ = S.solve(game, iterations=20_000, seed=3)
    show("live it20000_seed3", report)
else:
    print("(set POKER_EVAL_TOOLS to also run poker-eval live)")
