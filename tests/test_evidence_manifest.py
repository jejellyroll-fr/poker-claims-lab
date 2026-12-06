"""Published numbers must come from declared, regenerable experiments (issue #24).

The drift gate: ``results/evidence.jsonl`` is regenerated from
``results/manifest.toml`` and compared; a number edited by hand in the manifest,
in the evidence file or in a claim sheet fails here. The regeneration runs once
per session and is reused by every test (it is the slow part).
"""

import copy
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_evidence as check  # noqa: E402
import regenerate_evidence as regen  # noqa: E402
from poker_claims_lab.claims import load_claims  # noqa: E402

MANIFEST = regen.load_manifest()


@pytest.fixture(scope="session")
def rows():
    return regen.run_all(MANIFEST)


def test_manifest_is_internally_consistent():
    assert check.manifest_problems(MANIFEST, ROOT) == []


def test_every_claim_is_covered_by_an_experiment():
    covered = {claim for exp in MANIFEST["experiment"] for claim in exp["claims"]}
    assert covered == {c.id for c in load_claims(ROOT / "claims")}


def test_declared_values_match_regeneration(rows):
    assert check.declared_value_problems(MANIFEST, rows) == []


def test_committed_evidence_matches_regeneration(rows):
    assert check.evidence_problems(MANIFEST, rows) == []


def test_display_strings_are_still_in_the_sheets():
    assert check.display_problems(MANIFEST, ROOT) == []


def test_untraced_and_illustrative_numbers_are_documented():
    assert MANIFEST["illustrative"] and MANIFEST["untraced"]
    for entry in MANIFEST["illustrative"] + MANIFEST["untraced"]:
        assert entry["where"] and entry["what"] and entry["why"]


def test_a_tampered_manifest_value_is_detected(rows):
    tampered = copy.deepcopy(MANIFEST)
    output = next(o for o in tampered["experiment"][0]["outputs"] if "tolerance" in o)
    output["value"] = float(output["value"]) * 1.01 + 0.01
    problems = check.declared_value_problems(tampered, rows)
    assert problems and problems[0].startswith(tampered["experiment"][0]["id"])


def test_a_tampered_evidence_file_is_detected(rows, tmp_path):
    committed = [
        json.loads(line) for line in regen.EVIDENCE.read_text(encoding="utf-8").splitlines() if line.strip()
    ]
    committed[0]["outputs"][next(iter(committed[0]["outputs"]))] = "999999"
    path = tmp_path / "evidence.jsonl"
    path.write_text("".join(json.dumps(row) + "\n" for row in committed), encoding="utf-8")
    problems = check.evidence_problems(MANIFEST, rows, path)
    assert problems and committed[0]["id"] in problems[0]


def test_a_number_removed_from_a_sheet_is_detected(tmp_path):
    (tmp_path / "claims").mkdir()
    source = ROOT / "claims" / "EV-003.md"
    shutil.copy(source, tmp_path / "claims" / "EV-003.md")
    text = (tmp_path / "claims" / "EV-003.md").read_text(encoding="utf-8")
    (tmp_path / "claims" / "EV-003.md").write_text(text.replace("16.67", "16.70"), encoding="utf-8")
    manifest = {
        "experiment": [
            {
                "id": "ev003-mutual-profit",
                "outputs": [
                    {
                        "name": "villain_call_gain",
                        "value": 16.67,
                        "tolerance": 1e-3,
                        "display": "16.67",
                        "displays_in": ["claims/EV-003.md"],
                    }
                ],
            }
        ]
    }
    problems = check.display_problems(manifest, tmp_path)
    assert problems and "16.67" in problems[0]


def test_experiments_are_deterministic():
    recipe = next(exp for exp in MANIFEST["experiment"] if exp["id"] == "ev003-mutual-profit")
    first = regen.run_experiment(recipe)
    second = regen.run_experiment(recipe)
    assert first == second
