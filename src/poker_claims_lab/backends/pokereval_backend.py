"""Optional equity backend on top of poker-eval (``pip install pypoker-eval``).

poker-eval is licensed GPL-3.0-or-later. poker-claims-lab (Apache-2.0) never
bundles it and never imports it unless this module is used: it stays an
optional, separately installed dependency.

``poker_eval`` reports EV as an integer number of thousandths of the pot,
truncated (0.4353 comes back as 0.435), so each result can sit up to 0.001
below the exact value.
"""

from __future__ import annotations

from typing import Sequence

EV_RESOLUTION = 0.001


def available() -> bool:
    try:
        import pokereval  # noqa: F401
    except ImportError:
        return False
    return True


def equity(
    hands: Sequence[Sequence[str]],
    board: Sequence[str] = (),
    iterations: int | None = None,
    seed: int | None = None,
) -> list[float]:
    """Same contract as :func:`poker_claims_lab.equity.equity`, computed by poker-eval."""
    from pokereval import PokerEval

    padded = list(board) + ["__"] * (5 - len(board))
    kwargs = {"game": "holdem", "pockets": [list(h) for h in hands], "board": padded}
    if iterations is not None:
        kwargs["iterations"] = iterations
        if seed is not None:
            kwargs["seed"] = seed
    result = PokerEval().poker_eval(**kwargs)
    return [player["ev"] / 1000 for player in result["eval"]]
