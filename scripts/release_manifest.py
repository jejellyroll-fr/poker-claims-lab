"""Build an archive manifest for a research release of poker-claims-lab.

Issue #32: referencing ``main`` is not reproducible, so a release has to say
exactly what it contains. This script writes, as JSON, the commit being
released, every claim sheet with its outcome, maturity and review state, the
sub-hypotheses, the SHA-256 of every claim and evidence file, the environment
(Python, optional backends, seeds found in the example scripts) and, when it
exists, the experiment manifest produced for issue #24.

It is deliberately dependency-free and offline: standard library only, no
network access, no imports from ``poker_claims_lab``. That keeps it able to
describe old tags, whose source layout may differ from today's.

Usage::

    python scripts/release_manifest.py                       # HEAD, to stdout
    python scripts/release_manifest.py --out manifest.json   # HEAD, to a file
    python scripts/release_manifest.py --ref v1.0.0 --out m.json

``--ref`` may be any git revision. For the checked-out revision the working
tree is read (and ``dirty`` records whether it differs from the commit); for
any other revision the files are read from the git object database, so a
tagged release can be described after the fact.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import platform
import re
import subprocess
import sys
import tomllib
from pathlib import Path

MANIFEST_VERSION = 1

#: Backends the project can use without depending on them (see README).
OPTIONAL_BACKENDS = ("poker_eval", "openspiel", "pyspiel")

SEED = re.compile(r"\bseed\s*=\s*(\d+)")


def git(*args: str, cwd: Path) -> str:
    """Output of ``git`` or an empty string when the command fails."""
    result = subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True, check=False
    )
    return result.stdout.strip() if result.returncode == 0 else ""


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def project_metadata(root: Path) -> dict:
    """Name, version, licence and Python requirement declared in pyproject.toml."""
    path = root / "pyproject.toml"
    if not path.exists():
        return {}
    project = tomllib.loads(path.read_text(encoding="utf-8")).get("project", {})
    return {
        "name": project.get("name"),
        "version": project.get("version"),
        "license": project.get("license"),
        "requires_python": project.get("requires-python"),
        "repository": (project.get("urls") or {}).get("Repository"),
        "optional_dependencies": sorted((project.get("optional-dependencies") or {})),
    }


def front_matter(text: str) -> dict:
    """TOML metadata of a claim sheet, whatever schema version it uses.

    Both the current schema 2 (``outcome``) and the earlier one (``status``)
    are read, so a manifest can describe a release made before the rename.
    """
    lines = text.splitlines()
    start = 1 if lines and lines[0].strip() == "<!--" else 0
    try:
        end = next(i for i in range(start + 1, len(lines)) if lines[i].strip() == "+++")
    except StopIteration:
        raise ValueError("missing closing '+++' in the front matter") from None
    return tomllib.loads("\n".join(lines[start + 1 : end]))


class Source:
    """Reads files either from the working tree or from a git revision."""

    def __init__(self, root: Path, commit: str, head: str) -> None:
        self.root = root
        self.commit = commit
        self.from_tree = commit == head

    def names(self, folder: str) -> list[str]:
        """Markdown files directly inside ``folder`` (not in its sub-folders)."""
        if self.from_tree:
            base = self.root / folder
            return sorted(p.relative_to(self.root).as_posix() for p in base.glob("*.md"))
        listing = git("ls-tree", "-r", "--name-only", self.commit, "--", folder, cwd=self.root)
        return sorted(line for line in listing.splitlines() if line.endswith(".md") and line.count("/") == 1)

    def read(self, relpath: str) -> bytes | None:
        if self.from_tree:
            path = self.root / relpath
            return path.read_bytes() if path.exists() else None
        result = subprocess.run(
            ["git", "show", f"{self.commit}:{relpath}"], cwd=self.root, capture_output=True, check=False
        )
        return result.stdout if result.returncode == 0 else None

    def glob(self, folder: str, pattern: re.Pattern[str]) -> list[str]:
        if self.from_tree:
            base = self.root / folder
            if not base.exists():
                return []
            return sorted(
                p.relative_to(self.root).as_posix() for p in base.rglob("*") if p.is_file() and pattern.search(p.name)
            )
        listing = git("ls-tree", "-r", "--name-only", self.commit, "--", folder, cwd=self.root)
        return sorted(line for line in listing.splitlines() if pattern.search(line.rsplit("/", 1)[-1]))


def claim_entries(source: Source) -> list[dict]:
    """One entry per claim sheet, with sub-hypotheses and evidence digests."""
    entries = []
    for rel in source.names("claims"):
        if not rel.endswith(".md"):
            continue
        raw = source.read(rel)
        if raw is None:
            continue
        text = raw.decode("utf-8")
        meta = front_matter(text)
        evidence = []
        for path in meta.get("evidence", []):
            blob = source.read(path)
            evidence.append(
                {"path": path, "sha256": sha256(blob) if blob is not None else None,
                 "bytes": len(blob) if blob is not None else None}
            )
        translation = source.read(f"claims/fr/{Path(rel).stem}.md")
        subs = [
            {
                "id": sub.get("id"),
                "outcome": sub.get("outcome", sub.get("status")),
                "evidence_types": list(sub.get("evidence_types", [])),
                "note": sub.get("note", ""),
            }
            for sub in meta.get("subclaims", [])
        ]
        entries.append(
            {
                "id": meta.get("id", Path(rel).stem),
                "path": rel,
                "schema": meta.get("schema", 1),
                "title": meta.get("title"),
                "quantifier": meta.get("quantifier"),
                "outcome": meta.get("outcome", meta.get("status")),
                "evidence_types": list(meta.get("evidence_types", [])),
                "maturity": meta.get("maturity"),
                "model_validity": meta.get("model_validity"),
                "external_validity": meta.get("external_validity"),
                "review": meta.get("review"),
                "experiments": list(meta.get("experiments", [])),
                "references": list(meta.get("references", [])),
                "subclaims": subs,
                "sha256": sha256(raw),
                "translations": (
                    [{"path": f"claims/fr/{Path(rel).stem}.md", "sha256": sha256(translation)}]
                    if translation is not None
                    else []
                ),
                "evidence": evidence,
            }
        )
    return sorted(entries, key=lambda e: e["id"])


def seeds(source: Source) -> dict[str, list[int]]:
    """Seeds written literally in the example scripts, per script.

    This records declared reproducibility inputs; it is not a proof that every
    random draw goes through a seed.
    """
    found = {}
    for rel in source.glob("examples", re.compile(r"\.py$")):
        raw = source.read(rel)
        if raw is None:
            continue
        values = sorted({int(v) for v in SEED.findall(raw.decode("utf-8"))})
        if values:
            found[rel] = values
    return found


def experiments(source: Source) -> dict | None:
    """The issue #24 experiment manifest, when the repository has one."""
    for name in ("results/manifest.toml", "results/manifest.json"):
        raw = source.read(name)
        if raw is None:
            continue
        try:
            data = tomllib.loads(raw.decode("utf-8")) if name.endswith(".toml") else json.loads(raw.decode("utf-8"))
        except (tomllib.TOMLDecodeError, json.JSONDecodeError):
            return {"path": name, "sha256": sha256(raw), "parsed": False}
        rows = data.get("experiment") or data.get("experiments") or []
        return {
            "path": name,
            "sha256": sha256(raw),
            "parsed": True,
            "entries": len(rows),
            "ids": [row.get("id") for row in rows if isinstance(row, dict)],
        }
    return None


def generated_results(source: Source) -> list[dict]:
    """Recorded benchmark outputs shipped with the repository (data/)."""
    out = []
    for rel in source.glob("data", re.compile(r"\.(txt|csv|json|toml)$")):
        raw = source.read(rel)
        if raw is not None:
            out.append({"path": rel, "sha256": sha256(raw), "bytes": len(raw)})
    return out


def build(root: Path, ref: str = "HEAD") -> dict:
    commit = git("rev-parse", "--verify", f"{ref}^{{commit}}", cwd=root)
    if not commit:
        raise SystemExit(f"cannot resolve git ref {ref!r}")
    head = git("rev-parse", "HEAD", cwd=root)
    source = Source(root, commit, head)
    dirty = bool(git("status", "--porcelain", cwd=root)) if source.from_tree else False
    meta = project_metadata(root)
    entries = claim_entries(source)
    return {
        "manifest_version": MANIFEST_VERSION,
        "release": {
            "ref": ref,
            "commit": commit,
            "describe": git("describe", "--tags", "--always", "--long", commit, cwd=root),
            "tag": next(
                iter(
                    filter(
                        None,
                        git("tag", "--points-at", commit, cwd=root).splitlines(),
                    )
                ),
                None,
            ),
            "version": meta.get("version"),
            "dirty": dirty,
            "source": "working tree" if source.from_tree else "git object database",
        },
        "software": {
            "name": meta.get("name"),
            "license": meta.get("license"),
            "repository": meta.get("repository"),
            "requires_python": meta.get("requires_python"),
            "optional_dependencies": meta.get("optional_dependencies", []),
        },
        "claims": {
            "schema": max((e["schema"] for e in entries), default=None),
            "count": len(entries),
            "sheets": entries,
        },
        "experiments": experiments(source),
        "environment": {
            "python_version": platform.python_version(),
            "python_implementation": platform.python_implementation(),
            "platform": platform.platform(),
            "optional_backends": {
                name: importlib.util.find_spec(name) is not None for name in OPTIONAL_BACKENDS
            },
            "seeds": seeds(source),
        },
        "generated_results": generated_results(source),
        "data": {
            "permitted": [],
            "excluded": [
                "raw hand histories and any export containing personally identifying information",
                "third-party datasets whose licence does not allow redistribution",
            ],
            "note": "No real player hand histories are part of a release; see docs/RELEASES.md.",
        },
        "reconstruction": {
            "checkout": f"git clone {meta.get('repository')} && git checkout {commit}",
            "install": 'python -m pip install -e ".[dev]"',
            # `python -m` so this works when the scripts directory is not on PATH.
            "verify": "python -m poker_claims_lab check && python -m pytest",
            "evidence": "python scripts/release_manifest.py --ref "
            + (ref if ref != "HEAD" else commit),
            "tolerances": "Numerical checks use the tolerances of the tests in tests/; "
            "seeded simulations must reproduce their seed values.",
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build a release manifest for poker-claims-lab.")
    parser.add_argument("--repo", default=".", help="repository root (default: current directory)")
    parser.add_argument("--ref", default="HEAD", help="git revision to describe (default: HEAD)")
    parser.add_argument("--out", help="write the JSON here instead of stdout")
    args = parser.parse_args(argv)

    manifest = build(Path(args.repo).resolve(), args.ref)
    text = json.dumps(manifest, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"manifest for {manifest['release']['commit'][:12]} written to {args.out}", file=sys.stderr)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
