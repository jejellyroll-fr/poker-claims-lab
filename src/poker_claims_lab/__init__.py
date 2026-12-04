"""poker-claims-lab: testing poker strategy claims against proofs, counter-examples and data.

Modules
-------
claims      load and validate the claim sheets in ``claims/``
ev          expected value of simple betting decisions
equity      exact / Monte Carlo hold'em equity (pure Python)
kuhn        Kuhn poker: values, best responses, exploitability
cfr         vanilla counterfactual regret minimisation on Kuhn poker
river       one-street river toy game (bluff-catcher vs polarised range)
stats       winrate confidence, sample sizes, long-run variance
population  zero-skill population simulations (concentration, persistence)
icm         Malmuth-Harville Independent Chip Model
"""

__version__ = "0.1.0"
