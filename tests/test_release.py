"""Citation metadata and the release manifest (issue #32).

``CITATION.cff`` is YAML. PyYAML is not a dependency of this project (the
runtime is dependency-free), so this module reads the small YAML subset the
file uses -- top-level scalars, a list of mappings and a list of strings —
with an explicit indentation-based reader. It then checks the rules the
Citation File Format 1.2.0 schema imposes on those keys, and that the file
agrees with ``pyproject.toml``, ``LICENSE`` and ``NOTICE``.

The manifest tests run ``scripts/release_manifest.py`` as a subprocess, so
they exercise the real CLI, and compare it with the claim sheets parsed
independently here.
"""

import hashlib
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "release_manifest.py"
CFF = ROOT / "CITATION.cff"

#: CFF 1.2.0 required top-level keys.
CFF_REQUIRED = ("authors", "cff-version", "message", "title")
#: CFF 1.2.0 top-level keys; anything else is a schema violation.
CFF_KEYS = {
    "abstract", "authors", "cff-version", "commit", "contact", "date-released",
    "doi", "identifiers", "keywords", "license", "license-url", "message",
    "preferred-citation", "references", "repository", "repository-artifact",
    "repository-code", "title", "type", "url", "version",
}
#: The only two values CFF 1.2.0 allows for ``type``.
CFF_TYPES = {"software", "dataset"}


def _scalar(text: str):
    """A YAML scalar from the subset this file uses."""
    text = text.strip()
    if not text:
        return ""
    if text[0] in "\"'" and text[-1] == text[0] and len(text) > 1:
        return text[1:-1]
    if text.startswith("[") and text.endswith("]"):
        inner = text[1:-1].strip()
        return [_scalar(part) for part in inner.split(",")] if inner else []
    if text in ("true", "True"):
        return True
    if text in ("false", "False"):
        return False
    if re.fullmatch(r"-?\d+", text):
        return int(text)
    return text


def read_cff(text: str) -> dict:
    """Parse the YAML subset used by CITATION.cff (scalars, lists, list of maps)."""
    data: dict = {}
    lines = [line.rstrip() for line in text.splitlines()]
    i = 0
    key_re = re.compile(r"^([A-Za-z][\w-]*):(?:\s+(.*))?$")
    item_key_re = re.compile(r"^\s*-\s+([A-Za-z][\w-]*):(?:\s+(.*))?$")
    scalar_item_re = re.compile(r"^\s*-\s+(.*)$")
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        if line.startswith(" "):
            raise AssertionError(f"unexpected indentation at line {i + 1}: {line!r}")
        match = key_re.match(line)
        if not match:
            raise AssertionError(f"cannot parse line {i + 1}: {line!r}")
        key, value = match.group(1), match.group(2)
        i += 1
        if value is not None:
            data[key] = _scalar(value)
            continue
        # A block: either a list of mappings or a list of scalars.
        items: list = []
        while i < len(lines) and (not lines[i].strip() or lines[i].startswith(" ") or lines[i].lstrip().startswith("#")):
            current = lines[i]
            i += 1
            if not current.strip() or current.lstrip().startswith("#"):
                continue
            item = item_key_re.match(current)
            if item:
                entry = {item.group(1): _scalar(item.group(2) or "")}
                while i < len(lines) and lines[i].startswith("    "):
                    sub = lines[i].strip()
                    i += 1
                    if not sub or sub.startswith("#"):
                        continue
                    sub_match = key_re.match(sub)
                    if not sub_match:
                        raise AssertionError(f"cannot parse nested line: {sub!r}")
                    entry[sub_match.group(1)] = _scalar(sub_match.group(2) or "")
                items.append(entry)
                continue
            scalar = scalar_item_re.match(current)
            if not scalar:
                raise AssertionError(f"cannot parse list item: {current!r}")
            items.append(_scalar(scalar.group(1)))
        data[key] = items
    return data


def project() -> dict:
    return tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]


def claim_metadata(path: Path) -> dict:
    """Front matter of a claim sheet, read here rather than through the package."""
    lines = path.read_text(encoding="utf-8").splitlines()
    start = 1 if lines and lines[0].strip() == "<!--" else 0
    end = next(i for i in range(start + 1, len(lines)) if lines[i].strip() == "+++")
    return tomllib.loads("\n".join(lines[start + 1 : end]))


CFF_DATA = read_cff(CFF.read_text(encoding="utf-8"))
SHEETS = sorted((ROOT / "claims").glob("*.md"))
META = {claim_metadata(p)["id"]: claim_metadata(p) for p in SHEETS}


def run_manifest(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args], cwd=ROOT, capture_output=True, text=True, timeout=60
    )


@pytest.fixture(scope="module")
def manifest(tmp_path_factory) -> dict:
    out = tmp_path_factory.mktemp("release") / "manifest.json"
    result = run_manifest("--out", str(out))
    assert result.returncode == 0, result.stderr
    return json.loads(out.read_text(encoding="utf-8"))


# --- CITATION.cff -----------------------------------------------------------


def test_cff_has_the_required_keys_and_no_unknown_ones():
    assert set(CFF_DATA) <= CFF_KEYS, f"unknown keys: {set(CFF_DATA) - CFF_KEYS}"
    missing = [key for key in CFF_REQUIRED if not CFF_DATA.get(key)]
    assert missing == [], f"missing required keys: {missing}"


def test_cff_version_is_1_2_0():
    assert str(CFF_DATA["cff-version"]) == "1.2.0"


def test_cff_type_is_allowed():
    assert CFF_DATA["type"] in CFF_TYPES


def test_cff_authors_are_valid_people_or_entities():
    authors = CFF_DATA["authors"]
    assert isinstance(authors, list) and authors
    for author in authors:
        assert isinstance(author, dict), author
        is_entity = "name" in author
        is_person = "family-names" in author or "given-names" in author
        assert is_entity != is_person, f"author must be a person or an entity, not both: {author}"
        assert all(author.values()), f"empty value in author {author}"


def test_cff_license_is_apache_2_0_and_matches_the_repository():
    assert CFF_DATA["license"] == "Apache-2.0"
    assert project()["license"] in ("Apache-2.0", "Apache License 2.0")
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    assert "Apache License" in license_text and "Version 2.0" in license_text
    notice = (ROOT / "NOTICE").read_text(encoding="utf-8")
    assert "Apache License, Version 2.0" in notice


def test_cff_repository_url_matches_pyproject():
    declared = project()["urls"]["Repository"].removesuffix(".git").rstrip("/")
    assert CFF_DATA["repository-code"].removesuffix(".git").rstrip("/") == declared
    assert str(CFF_DATA["url"]).removesuffix(".git").rstrip("/") == declared


def test_cff_version_matches_the_package():
    assert CFF_DATA["version"] == project()["version"]


def test_cff_date_is_iso():
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(CFF_DATA["date-released"]))


def test_cff_claims_no_doi_yet():
    """A DOI needs maintainer approval before any deposit (docs/RELEASES.md)."""
    assert "doi" not in CFF_DATA
    assert "identifiers" not in CFF_DATA


def test_cff_mentions_the_release_manifest():
    """Citing a branch is not reproducible: the message must ask for a release."""
    assert "release" in CFF_DATA["message"].lower()


# --- manifest ---------------------------------------------------------------


def test_manifest_identity_matches_the_checked_out_commit(manifest):
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    release = manifest["release"]
    assert release["commit"] == head
    assert release["ref"] == "HEAD"
    assert release["version"] == project()["version"]
    assert re.fullmatch(r"[0-9a-f]{40}", release["commit"])
    dirty = bool(
        subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    )
    assert release["dirty"] is dirty


def test_manifest_covers_every_claim_with_outcome_and_review(manifest):
    sheets = {entry["id"]: entry for entry in manifest["claims"]["sheets"]}
    assert set(sheets) == set(META)
    assert manifest["claims"]["count"] == len(META)
    for cid, meta in META.items():
        entry = sheets[cid]
        assert entry["outcome"] == meta.get("outcome", meta.get("status")), cid
        assert entry["review"] == meta["review"], cid
        assert entry["path"] == f"claims/{cid}.md"
        assert re.fullmatch(r"[0-9a-f]{64}", entry["sha256"]), cid
        assert len(entry["subclaims"]) == len(meta.get("subclaims", [])), cid
        assert entry["evidence"], f"{cid} lists no evidence path"


def test_manifest_records_evidence_digests(manifest):
    for entry in manifest["claims"]["sheets"]:
        for item in entry["evidence"]:
            assert item["sha256"] is None or re.fullmatch(r"[0-9a-f]{64}", item["sha256"]), item
            assert (ROOT / item["path"]).exists() or item["sha256"] is None, item


def test_manifest_is_self_contained(manifest):
    for key in ("manifest_version", "release", "software", "claims", "environment", "reconstruction", "data"):
        assert key in manifest, key
    commands = manifest["reconstruction"]
    for key in ("checkout", "install", "verify", "evidence"):
        assert commands.get(key), key
    assert manifest["release"]["commit"] in commands["checkout"]
    assert manifest["environment"]["python_version"]
    assert manifest["environment"]["seeds"], "no seed was found in the example scripts"


def test_manifest_environment_lists_optional_backends(manifest):
    backends = manifest["environment"]["optional_backends"]
    assert {"poker_eval", "openspiel"} <= set(backends)
    assert all(isinstance(value, bool) for value in backends.values())


def test_manifest_tolerates_a_missing_experiment_manifest(manifest):
    if (ROOT / "results" / "manifest.toml").exists() or (ROOT / "results" / "manifest.json").exists():
        pytest.skip("the experiment manifest exists; its absence cannot be tested here")
    assert manifest["experiments"] is None


def test_manifest_is_deterministic(tmp_path):
    first, second = tmp_path / "a.json", tmp_path / "b.json"
    assert run_manifest("--out", str(first)).returncode == 0
    assert run_manifest("--out", str(second)).returncode == 0
    assert first.read_bytes() == second.read_bytes()


def test_manifest_can_describe_an_older_revision(tmp_path):
    previous = subprocess.run(
        ["git", "rev-parse", "--verify", "HEAD~1"], cwd=ROOT, capture_output=True, text=True
    ).stdout.strip()
    if not previous:
        pytest.skip("no parent commit")
    out = tmp_path / "old.json"
    result = run_manifest("--ref", "HEAD~1", "--out", str(out))
    assert result.returncode == 0, result.stderr
    old = json.loads(out.read_text(encoding="utf-8"))
    assert old["release"]["commit"] == previous
    assert old["release"]["source"] == "git object database"
    # On a pull request HEAD~1 is the tip of the base branch, which does not
    # contain the sheets this commit adds: the expectations come from that
    # revision's own tree, not from the working tree.
    tree = subprocess.run(
        ["git", "ls-tree", "-r", "--name-only", previous, "claims"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    expected = sorted(name for name in tree.splitlines() if re.fullmatch(r"claims/[A-Z]+-\d{3}\.md", name))
    assert expected, f"{previous} has no claim sheet"
    assert old["claims"]["count"] == len(expected)
    assert sorted(entry["path"] for entry in old["claims"]["sheets"]) == expected
    # An older schema is read too: outcome comes from `status` when needed.
    assert all(entry["outcome"] for entry in old["claims"]["sheets"])


def test_manifest_rejects_an_unknown_ref():
    result = run_manifest("--ref", "no-such-ref-xyz")
    assert result.returncode != 0
    assert "cannot resolve" in result.stderr


def test_script_is_offline():
    source = SCRIPT.read_text(encoding="utf-8")
    code = "\n".join(line for line in source.splitlines() if line.strip().startswith(("import ", "from ")))
    for forbidden in ("urllib", "requests", "socket", "http.client", "aiohttp", "httpx"):
        assert forbidden not in code, f"{forbidden} would make the manifest builder depend on the network"


# --- tagged releases --------------------------------------------------------

def git_stdout(*args: str) -> str | None:
    """Standard output of a git command, or ``None`` when it fails."""
    result = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return result.stdout if result.returncode == 0 else None


def git_blob(*args: str) -> bytes | None:
    result = subprocess.run(["git", *args], cwd=ROOT, capture_output=True)
    return result.stdout if result.returncode == 0 else None


def released_tags() -> list[str]:
    """Tags whose tree ships ``releases/<tag>/manifest.json``."""
    shipped = []
    for tag in (git_stdout("tag", "--list", "v*") or "").splitlines():
        if git_stdout("ls-tree", "-r", "--name-only", tag, "--", f"releases/{tag}/manifest.json"):
            shipped.append(tag)
    return shipped


RELEASED_TAGS = released_tags()


def manifest_files(manifest: dict) -> list[tuple[str, str]]:
    """Every (path, sha256) the manifest claims for the released content."""
    files: list[tuple[str, str]] = []
    for sheet in manifest["claims"]["sheets"]:
        files.append((sheet["path"], sheet["sha256"]))
        for translation in sheet["translations"]:
            files.append((translation["path"], translation["sha256"]))
        for evidence in sheet["evidence"]:
            if evidence["sha256"]:
                files.append((evidence["path"], evidence["sha256"]))
    for result in manifest.get("generated_results") or []:
        files.append((result["path"], result["sha256"]))
    if manifest.get("experiments"):
        files.append((manifest["experiments"]["path"], manifest["experiments"]["sha256"]))
    return files


def check_manifest_against_tag(tag: str) -> None:
    """Assert that the manifest shipped by ``tag`` describes that tag's tree.

    A manifest cannot contain the SHA of the commit that adds it, so the tag
    points at the commit shipping the manifest and the manifest describes its
    parent. The only file the tagged commit may add is the manifest itself.
    """
    tagged = (git_stdout("rev-parse", f"{tag}^{{commit}}") or "").strip()
    assert re.fullmatch(r"[0-9a-f]{40}", tagged), tag
    raw = git_stdout("show", f"{tag}:releases/{tag}/manifest.json")
    assert raw is not None, f"{tag} does not ship releases/{tag}/manifest.json"
    manifest = json.loads(raw)
    assert manifest["release"]["tag"] == tag

    described = manifest["release"]["commit"]
    assert re.fullmatch(r"[0-9a-f]{40}", described)
    assert (git_stdout("rev-parse", f"{described}^{{commit}}") or "").strip() == described
    assert described == (git_stdout("rev-parse", f"{tagged}^") or "").strip(), (
        f"{tag}: the manifest must describe the tagged commit's parent"
    )
    changed = (git_stdout("diff", "--name-only", described, tagged) or "").splitlines()
    assert changed == [f"releases/{tag}/manifest.json"], changed

    for path, digest in manifest_files(manifest):
        blob = git_blob("show", f"{tag}:{path}")
        assert blob is not None, f"{tag}: {path} is not in the tagged tree"
        assert hashlib.sha256(blob).hexdigest() == digest, (tag, path)

    tagged_pyproject = tomllib.loads(git_stdout("show", f"{tag}:pyproject.toml"))
    assert manifest["release"]["version"] == tagged_pyproject["project"]["version"]
    assert manifest["software"]["name"] == tagged_pyproject["project"]["name"]


@pytest.mark.parametrize("tag", RELEASED_TAGS)
def test_every_tag_ships_the_manifest_it_describes(tag):
    check_manifest_against_tag(tag)


def test_the_current_version_tag_ships_its_manifest():
    """The release a checkout calls current must be verifiable from its tag."""
    tag = f"v{project()['version']}"
    if not git_stdout("rev-parse", "--verify", f"{tag}^{{commit}}"):
        pytest.skip(f"{tag} is not in this checkout; CI fetches tags")
    check_manifest_against_tag(tag)
