from fractions import Fraction as F
import pytest
from poker_claims_lab import polar_benchmark as p
from poker_claims_lab.subgame import RiverGame, range_of


def test_exact_equilibrium_and_deviations():
    assert p.residual(F(1,2), F(1,2)) == dict(bettor_gain=0, caller_gain=0, nash_conv=0)
    assert p.residual(F(1), F(1,2))["caller_gain"] > 0
    assert p.best_response(F(1,4)) == 1
    assert p.best_response(F(3,4)) == 0
    assert p.value(F(1), F(1,4)) > p.value(F(1,2), F(1,4))
    assert p.value(F(0), F(3,4)) > p.value(F(1,2), F(3,4))


def test_real_card_subgame_matches_exact_polar_values():
    game = RiverGame(("As","Kd","7c","4h","2s"), range_of(["AcAh","QcJd"]),
                     range_of(["KcKh"]), 10, 10)
    for bluff in (F(0), F(1,2), F(1)):
        for call in (F(0), F(1,4), F(1,2), F(3,4), F(1)):
            assert game.value([1, float(bluff)], [float(call)]) == pytest.approx(float(p.value(bluff, call)))
    assert game.exploitability([1, 0.5], [0.5]) == pytest.approx(0)


def test_separate_seeds():
    assert p.protocol()["seed"] != p.protocol()["holdout_seed"]


def test_frozen_polar_protocol():
    import hashlib
    import json
    from pathlib import Path
    raw = (Path(__file__).resolve().parents[1] / "results/exp-002-polar-protocol-v1.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "ef7bd1901ca310ace6bd6da1ec37fdf01580c03ba97ac034daca9c7368210e62"
    assert json.loads(raw) == p.protocol()
