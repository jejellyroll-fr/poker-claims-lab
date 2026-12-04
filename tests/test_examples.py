"""Every example script runs and exits cleanly (examples are evidence for claim sheets)."""

import subprocess
import sys

import pytest

from poker_claims_lab.claims import repo_root

EXAMPLES = sorted((repo_root() / "examples").glob("*.py"))
ARGS = {"kuhn_cfr_convergence.py": ["1000"]}  # keep CI fast


def test_examples_exist():
    assert len(EXAMPLES) >= 7


@pytest.mark.parametrize("script", EXAMPLES, ids=lambda p: p.name)
def test_example_runs(script):
    result = subprocess.run(
        [sys.executable, str(script), *ARGS.get(script.name, [])],
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip()
