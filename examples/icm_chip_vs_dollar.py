"""ICM-001: chips are not money, and ICM is one model of the conversion.

Three players left, payouts 50/30/20.
"""

from poker_claims_lab import icm

stacks, payouts = [5000, 3000, 2000], [50, 30, 20]
equity = icm.icm_equity(stacks, payouts)
for i, (chips, share, money) in enumerate(zip(stacks, icm.chip_share(stacks), equity)):
    print(f"player {i}: {chips:>5} chips = {share:5.1%} of chips -> ${money:6.2f} = {money / sum(payouts):5.1%} of prizes")

rp = icm.risk_premium(stacks, payouts, hero=1, villain=0)
print(f"\nplayer 1 calling an all-in from player 0: break-even equity "
      f"{rp['chip_ev_break_even']:.0%} in chips vs {rp['icm_break_even']:.1%} under ICM")

print(f"\nwinner-take-all, same stacks: {[round(x, 2) for x in icm.icm_equity(stacks, [100])]} (ICM = chip EV)")
