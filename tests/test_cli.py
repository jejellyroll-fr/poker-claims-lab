"""The console script declared in pyproject.toml is what an install provides.

A console script only exists once the package is installed. The test that runs
it therefore fails, not skips, when the distribution is installed without the
script, and skips only in a bare source tree that has nothing to run.
"""

from __future__ import annotations

import importlib
import os
import subprocess
import sys
import sysconfig
import tomllib
from pathlib import Path

import pytest

from poker_claims_lab.claims import repo_root

ROOT = repo_root()
ENTRY_POINT = "poker_claims_lab"


def declared_target() -> str:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    return project.get("scripts", {}).get(ENTRY_POINT, "")


def installed_here() -> bool:
    """Whether *this* interpreter was given the package by an installer.

    ``importlib.metadata`` is not enough: a source tree that was ever installed
    editable keeps a ``*.egg-info`` directory, which looks like a distribution
    to an interpreter that only found it through ``PYTHONPATH``.
    """
    site = Path(sysconfig.get_path("purelib"))
    return any(site.glob("poker_claims_lab-*.dist-info"))


def test_declared_entry_point_resolves_to_a_callable():
    target = declared_target()
    assert target, "pyproject.toml declares no console script"
    module, _, attribute = target.partition(":")
    assert module and attribute, target
    assert callable(getattr(importlib.import_module(module), attribute))


def test_installed_command_prints_what_the_module_prints():
    if not installed_here():
        if os.environ.get("CI"):
            pytest.fail(f"CI installs the package, so {ENTRY_POINT} must be installed and run here")
        pytest.skip("this interpreter has no install: a source tree provides no console script")
    # pip writes the script into the running interpreter's scripts directory.
    script = Path(sysconfig.get_path("scripts")) / ENTRY_POINT
    assert script.is_file(), f"the installed package provides no {ENTRY_POINT} in {script.parent}"
    installed = subprocess.run(
        [str(script), "check"], cwd=ROOT, capture_output=True, text=True, timeout=180
    )
    module = subprocess.run(
        [sys.executable, "-m", "poker_claims_lab", "check"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=180,
    )
    assert installed.returncode == 0, installed.stderr
    assert module.returncode == 0, module.stderr
    assert "claim sheets valid" in installed.stdout
    assert installed.stdout == module.stdout
