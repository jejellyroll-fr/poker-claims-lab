"""Cross-validation against independent oracles and (optionally) OpenSpiel (issue #26).

The fixture in ``tests/fixtures/crossvalidation.json`` is recorded by
``scripts/openspiel_crossvalidation.py``. These tests do two things:

* they re-derive the numbers in the fixture from an implementation that does
  not call the repository's own code, and check that the repository agrees,
  so no value is trusted just because it is written down;
* they check that the fixture, the recorded solver runs and the conventions
  are what the documentation claims, and that the OpenSpiel comparison is
  skipped — never faked — when ``pyspiel`` is absent.

Nothing here supports a general solver-correctness claim: two small games and
six recorded runs are a benchmark, not a validation (docs/CROSSVALIDATION.md).
"""

import importlib.util
import json
from pathlib import Path

import pytest

from poker_claims_lab import guarantees, kuhn

ROOT = Path(__file__).resolve().parents[1]
FIXTURE_PATH = ROOT / "tests" / "fixtures" / "crossvalidation.json"
FIXTURE = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))


def _load_harness():
    spec = importlib.util.spec_from_file_location(
        "crossvalidation_harness", ROOT / "scripts" / "openspiel_crossvalidation.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


HARNESS = _load_harness()
EXACT_TOL = FIXTURE["local_tolerance"]
GRID_TOL = FIXTURE["grid_tolerance"]
PROFILES = HARNESS.repository_profiles()


# --- the fixture itself ------------------------------------------------------


def test_fixture_declares_the_conventions_it_converted():
    conventions = FIXTURE["conventions"]
    assert "nash_conv" in conventions and "exploitability" in conventions
    assert "half" in conventions["exploitability"]
    assert "poker-eval" in conventions["exploitability"]
    assert "one action per information set" in conventions["best_response"]
    assert "P1" in conventions["utility"]


def test_fixture_records_what_it_does_not_establish():
    limits = " ".join(FIXTURE["validity"]["does_not_establish"])
    assert "solver is correct in general" in limits
    assert "NLHE" in limits


# --- the independent oracle --------------------------------------------------


def test_independent_reference_reproduces_the_recorded_fixture():
    """Re-run the oracle; the fixture must be derivable, not typed by hand."""
    report = HARNESS.local_report()
    assert report["problems"] == []
    for name, row in report["kuhn"].items():
        recorded = FIXTURE["local"]["kuhn"][name]["independent"]
        for key, value in row["independent"].items():
            assert value == pytest.approx(recorded[key], abs=EXACT_TOL), f"{name}/{key}"
        for key, value in row["repository"].items():
            assert value == pytest.approx(recorded[key], abs=EXACT_TOL), f"{name}/{key} (repository)"


def test_every_profile_agrees_within_the_predeclared_tolerance():
    for name, row in FIXTURE["local"]["kuhn"].items():
        for key, delta in row["delta"].items():
            assert delta <= EXACT_TOL, f"{name}/{key} differs by {delta}"


@pytest.mark.parametrize("name", sorted(PROFILES))
def test_repository_matches_the_independent_oracle(name):
    s1, s2 = PROFILES[name]
    recorded = FIXTURE["local"]["kuhn"][name]["independent"]
    assert kuhn.value(s1, s2) == pytest.approx(recorded["value_p1"], abs=EXACT_TOL)
    assert guarantees.nash_conv(s1, s2) == pytest.approx(recorded["nash_conv"], abs=EXACT_TOL)
    assert kuhn.best_response_p1(s2)[0] == pytest.approx(recorded["br_p1"], abs=EXACT_TOL)
    assert kuhn.best_response_p2(s1)[0] == pytest.approx(recorded["br_p2"], abs=EXACT_TOL)


@pytest.mark.parametrize("alpha", [0.0, 1 / 3])
def test_equilibrium_profiles_have_zero_residual(alpha):
    s1, s2 = kuhn.equilibrium(alpha)
    assert guarantees.nash_conv(s1, s2) == pytest.approx(0.0, abs=1e-12)
    assert kuhn.value(s1, s2) == pytest.approx(-1 / 18, abs=1e-12)


def test_exploitability_convention_is_half_the_nash_conv():
    s1, s2 = PROFILES["uniform"]
    assert kuhn.exploitability(s1, s2) * 2 == pytest.approx(guarantees.nash_conv(s1, s2), abs=1e-12)
    assert FIXTURE["local"]["kuhn"]["uniform"]["repository"]["exploitability"] == pytest.approx(
        FIXTURE["local"]["kuhn"]["uniform"]["repository"]["nash_conv"] / 2, abs=1e-12
    )


def test_river_security_matches_the_closed_forms():
    oracle = FIXTURE["local"]["oracle"]
    one = oracle["river_caller_security_one_size"]["caller_value"]
    two = oracle["river_caller_security_two_sizes"]["caller_value"]
    assert one == pytest.approx(5 / 8, abs=GRID_TOL)
    assert two == pytest.approx(7 / 12, abs=GRID_TOL)
    report = guarantees.abstraction_report()
    assert one == pytest.approx(float(report.abstract_guarantee), abs=GRID_TOL)
    assert two == pytest.approx(float(report.full_game_value), abs=GRID_TOL)


def test_clairvoyant_response_strictly_beats_the_legal_one():
    recorded = FIXTURE["local"]["oracle"]["clairvoyance"]
    assert recorded["gap"] > 1e-9
    assert recorded["clairvoyant"] > recorded["legal"]
    # Against the equilibrium P2 the legal response earns the game value,
    # while a response that sees P2's card earns a third of a chip per hand.
    assert recorded["legal"] == pytest.approx(-1 / 18, abs=1e-9)
    assert recorded["clairvoyant"] == pytest.approx(1 / 3, abs=1e-9)


# --- the recorded solver runs ------------------------------------------------


def test_recorded_solver_runs_still_match_the_stored_files():
    derived = HARNESS.solver_runs()
    recorded = FIXTURE["local"]["solver_runs"]
    assert len(derived["runs"]) == 6
    assert derived["runs"] == recorded["runs"]
    assert derived["dispersion"]["range"] == pytest.approx(recorded["dispersion"]["range"], abs=1e-12)
    assert {row["seed"] for row in recorded["runs"]} == {1, 2}
    assert {row["iterations"] for row in recorded["runs"]} == {2000, 20000, 200000}


# --- OpenSpiel is optional ---------------------------------------------------


def test_the_harness_imports_without_pyspiel():
    assert HARNESS.openspiel_version() is None or isinstance(HARNESS.openspiel_version(), str)
    assert HARNESS.OPENSPIEL_REQUIRED_VERSION.count(".") >= 1


def test_the_fixture_says_whether_openspiel_actually_ran():
    block = FIXTURE["openspiel"]
    assert block["required_version"] == HARNESS.OPENSPIEL_REQUIRED_VERSION
    if block.get("recorded"):
        assert block["rows"] and block["version"]
    else:
        assert block["recorded"] is None
        assert "not installed" in block["note"]
        assert block["note"].count("--record") == 1


def test_openspiel_crosscheck_when_available():
    pytest.importorskip(
        "pyspiel",
        reason="pyspiel is not installed: the OpenSpiel half of issue #26 is an optional backend; "
        "the independent oracle and the recorded fixture still run",
    )
    report = HARNESS.openspiel_report()
    assert report["problems"] == []
    assert report["rows"]["equilibrium_alpha_0"]["nash_conv"] == pytest.approx(0.0, abs=1e-9)
