import json
from pathlib import Path

import pytest

from poker_claims_lab.opponent_robustness import (
    SCENARIOS, PROFILES, best_policy, estimated_policy, exposure_control,
    policy_value, private_composition_control, probabilities, protocol,
    response_probabilities, texture_control,
)


def test_matched_public_textures_and_hidden_information():
    uniform = texture_control(folds=(0.8, 0.8))
    heterogeneous = texture_control()
    assert uniform["always_bluff"] == pytest.approx(6)
    assert uniform["observable"] == pytest.approx(6)
    assert heterogeneous["conditional_bluff"] == pytest.approx((-2, 8))
    assert heterogeneous["always_bluff"] == pytest.approx(6)
    assert heterogeneous["observable"] == pytest.approx(6.4)
    assert heterogeneous["hidden"] == pytest.approx(6)
    assert heterogeneous["conditioning_gain"] == pytest.approx(0.4)
    assert texture_control((0.8, 0.2))["always_bluff"] == pytest.approx(0)
    assert texture_control((0.5, 0.5))["observable"] == pytest.approx(4)
    assert texture_control(folds=(0.5, 0.5))["observable"] == 0
    assert texture_control((0, 0)) is None
    with pytest.raises(ValueError):
        texture_control(folds=(1.1, 0))


def test_matched_private_composition_can_change_decision():
    result = private_composition_control()
    assert result["weak"]["fold"] == result["strong"]["fold"] == 0.8
    assert result["weak"]["check"] == pytest.approx(8)
    assert result["weak"]["bet"] == pytest.approx(6)
    assert result["strong"]["check"] == pytest.approx(8)
    assert result["strong"]["bet"] == pytest.approx(12)
    assert result["weak"]["action"] == "check"
    assert result["strong"]["action"] == "bet"


def test_exposure_censoring_and_invalid_probabilities():
    result = exposure_control()
    assert result["opportunity"] == pytest.approx((1 / 3, 2 / 3))
    assert result["observed_bet"] == pytest.approx((1 / 9, 8 / 9))
    assert result["observed_fold"] == pytest.approx(38 / 45)
    assert exposure_control(bets=(0, 0))["observed_fold"] is None
    assert exposure_control(opportunities=(0, 0))["opportunity"] is None
    assert response_probabilities(0.4, 0.1) == pytest.approx((0.4, 0.5, 0.1))
    with pytest.raises(ValueError):
        response_probabilities(0.8, 0.3)
    with pytest.raises(ValueError):
        exposure_control(arrival=(0.7, 0.7))
    with pytest.raises(ValueError):
        estimated_policy(SCENARIOS[0], ((1, 0, 0), (1, 0, 0)), 0)


def test_fixed_and_adaptive_policies_have_legal_information():
    bluff = SCENARIOS[0]
    assert best_policy(bluff, "fixed") == (0, 1)
    assert policy_value(bluff, "fixed", (1, 1)) == pytest.approx(6)
    assert policy_value(bluff, "fixed", (0, 1)) == pytest.approx(6.4)
    assert best_policy(bluff, "overdefend") == (0, 0)
    assert best_policy(bluff, "underdefend") == (1, 1)
    assert probabilities("adaptive", (0, 0)) != probabilities("adaptive", (1, 1))
    assert probabilities("fixed", (0, 0)) == probabilities("fixed", (1, 1))
    for profile in PROFILES:
        for policy in ((0, 0), (0, 1), (1, 0), (1, 1)):
            for p in probabilities(profile, policy, True):
                assert min(p) >= 0
                assert sum(p) == pytest.approx(1)


def test_sample_estimates_and_conservative_rule():
    scenario = SCENARIOS[0]
    observed = ((0.4, 0.5, 0.1), (0.9, 0.08, 0.02))
    assert estimated_policy(scenario, observed, 500) == (0, 1)
    assert estimated_policy(scenario, observed, 20, conservative=True) == (0, 1)
    near = ((0.51, 0.39, 0.1), (0.49, 0.41, 0.1))
    assert estimated_policy(scenario, near, 20) == (1, 0)
    assert estimated_policy(scenario, near, 20, conservative=True) == (0, 0)


def test_protocol_separates_seeds_and_contexts():
    spec = protocol()
    assert spec["calibration_seed"] != spec["validation_seed"]
    assert {s["name"] for s in spec["scenarios"]} == {
        "bluff", "thin_value", "check_range_attack", "cbet", "vs_check_raise"
    }
    assert spec["texture_weights"] == (0.2, 0.8)
    assert json.dumps(spec, sort_keys=True) == json.dumps(protocol(), sort_keys=True)


def test_prespecified_protocol_digest():
    import hashlib
    encoded = (json.dumps(protocol(), indent=2, sort_keys=True) + "\n").encode()
    assert hashlib.sha256(encoded).hexdigest() == (
        "77d6ae9c71953e906602361a6c1ced9e592b92e60f01a3f5b8321559dc093b12"
    )
