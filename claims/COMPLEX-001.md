+++
id = "COMPLEX-001"
title = "More complex games give bigger edges"
claim = "The more complex a poker variant, the larger the edge a skilled player necessarily has."
status = "counterexample"
review = "unreviewed"
scope = "Two-player games; computed exactly in Kuhn poker."
assumptions = [
  "Edge means expected chips per hand against a given opponent.",
  "Complexity is measured by the size of the game (number of information sets).",
]
method = "Exact best-response edge in Kuhn poker (12 information sets) against simple non-equilibrium opponents."
evidence = ["examples/kuhn_gto_vs_best_response.py", "tests/test_kuhn.py"]
references = ["kuhn1950"]
+++

## Claim

"PLO (or mixed games) is more complex, so good players have a bigger edge."

## Analysis

Edge is a property of a *pair* of strategies, not of a game. Kuhn poker has
12 information sets, yet against an opponent who always bets and calls, a
best response wins +0.3333 chips per hand, against a game value of −0.0556:
a swing of almost 0.39 chips with an ante of 1.

Conversely, in a symmetric game of any size, two players using the same
strategy have zero edge over a full rotation of positions.

Complexity can make mistakes more likely, which may increase edges in
practice, but that is an empirical statement about players, not a
consequence of complexity.

## Verdict

**Counter-example** to the universal claim. What survives, as an open
empirical question: in real populations, does the spread of winrates grow
with game complexity?

## Open questions

Compare winrate dispersion across variants in hand-history data, at
comparable stakes and with the same players where possible.
