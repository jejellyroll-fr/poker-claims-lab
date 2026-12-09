"""Citation metadata and the release manifest (issue #32).

``CITATION.cff`` is YAML. PyYAML is not a dependency of this project (the
runtime is dependency-free), so this module reads the small YAML subset the
file uses -- top-level scalars, a list of mappings and a list of strings —
with an explicit indentation-based reader. It then checks the rules the
Citation File Format 1.2.0 schema imposes on those keys, and that the file
agrees with ``pyproject.toml``, ``LICENSE`` and ``NOTICE``, and that
``pyproject.toml``, ``CITATION.cff`` and the package's ``__version__`` all
declare the same version.

The manifest tests run ``scripts/release_manifest.py`` as a subprocess, so
they exercise the real CLI, and compare it with the claim sheets parsed
independently here.
"""

import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

import poker_claims_lab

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


def test_pyproject_cff_and_the_package_declare_one_version():
    """Only the CFF is checked today: a missed edit would ship the wrong version."""
    pyproject = project()["version"]
    cff = CFF_DATA["version"]
    package = poker_claims_lab.__version__
    assert pyproject == cff == package, (
        f"pyproject.toml says {pyproject}, CITATION.cff says {cff}, "
        f"poker_claims_lab.__version__ says {package}"
    )


def test_cff_date_is_iso():
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(CFF_DATA["date-released"]))


def test_cff_date_is_not_older_than_the_newest_release():
    """The date said 2026-12-08 after v0.1.2 and v0.1.3 were tagged on 2026-12-09.

    The tag date is the date of the commit it points at, so a lightweight tag
    and an annotated one are read the same way. ISO dates compare as strings.
    """
    tags = released_tags()
    if not tags:
        pytest.skip("no released tag in this checkout; CI fetches tags")
    newest = max(tags, key=version_key)
    tagged = (git_stdout("log", "-1", "--format=%cs", newest) or "").strip()
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", tagged), f"no commit date for {newest}"
    released = str(CFF_DATA["date-released"])
    assert released >= tagged, (
        f"date-released is {released}, but {newest} was tagged on {tagged}: "
        "a citation must not date the software before its newest release"
    )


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

CHECK = ROOT / "scripts" / "check_release_tag.py"


def git_stdout(*args: str) -> str | None:
    """Standard output of a git command, or ``None`` when it fails."""
    result = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return result.stdout if result.returncode == 0 else None


def released_tags() -> list[str]:
    """Tags whose tree ships ``releases/<tag>/manifest.json``."""
    shipped = []
    for tag in (git_stdout("tag", "--list", "v*") or "").splitlines():
        if git_stdout("ls-tree", "-r", "--name-only", tag, "--", f"releases/{tag}/manifest.json"):
            shipped.append(tag)
    return shipped


def version_key(tag: str) -> tuple[int, ...]:
    return tuple(int(part) for part in tag[1:].split("."))


def bash_blocks(path: Path) -> list[str]:
    """The fenced ``bash`` blocks of a Markdown file, one string per block."""
    blocks: list[str] = []
    body: list[str] | None = None
    for line in path.read_text(encoding="utf-8").splitlines():
        if body is None and line.strip() == "```bash":
            body = []
        elif body is not None and line.strip() == "```":
            blocks.append("\n".join(body))
            body = None
        elif body is not None:
            body.append(line)
    return blocks


RELEASED_TAGS = released_tags()


def check_manifest_against_tag(tag: str) -> None:
    """Run the checker; the verification itself lives in scripts/check_release_tag.py."""
    result = subprocess.run(
        [sys.executable, str(CHECK), tag], cwd=ROOT, capture_output=True, text=True, timeout=60
    )
    assert result.returncode == 0, result.stderr
    assert tag in result.stdout


@pytest.mark.parametrize("tag", RELEASED_TAGS)
def test_every_tag_ships_the_manifest_it_describes(tag):
    check_manifest_against_tag(tag)


def test_the_current_version_tag_ships_its_manifest():
    """The release a checkout calls current must be verifiable from its tag."""
    tag = f"v{project()['version']}"
    if not git_stdout("rev-parse", "--verify", f"{tag}^{{commit}}"):
        pytest.skip(f"{tag} is not in this checkout; CI fetches tags")
    check_manifest_against_tag(tag)


def test_the_roadmap_names_the_newest_release():
    """The release row went stale once: it still called v0.1.1 the first release.

    It names older tags on purpose, since v0.1.0 is kept as the superseded one,
    so the rule is about the newest tag it names, not about the only one.
    """
    rows = [
        line
        for line in (ROOT / "ROADMAP.md").read_text(encoding="utf-8").splitlines()
        if "| Archival release |" in line
    ]
    assert len(rows) == 1, f"expected one archival-release row, found {len(rows)}: {rows}"
    row = rows[0]
    tags = released_tags()
    if not tags:
        pytest.skip("no released tag in this checkout; CI fetches tags")
    newest = max(tags, key=version_key)
    named = re.findall(r"v\d+\.\d+\.\d+", row)
    assert named, f"the release row names no tag: {row}"
    current = max(named, key=version_key)
    assert current == newest, (
        f"the release row calls {current} the current release, but the newest release "
        f"is {newest}: name {newest} with its manifest"
    )
    assert f"releases/{newest}/manifest.json" in row, (
        f"the release row names {newest} without linking its manifest: {row}"
    )


USAGE_LINE = re.compile(r"^\s*(?:python |sh |git )")
EXAMPLE_PHRASE = re.compile(r"for example v\d+\.\d+\.\d+")


def usage_examples(source: Path) -> list[tuple[int, str]]:
    """(line number, text) of the usage examples a script shows.

    Two shapes: a command indented in the module docstring, as a reader types
    it, and the ``for example vX.Y.Z`` phrase of a help or error message.
    """
    return [
        (number, line)
        for number, line in enumerate(source.read_text(encoding="utf-8").splitlines(), 1)
        if USAGE_LINE.match(line) or EXAMPLE_PHRASE.search(line)
    ]


def test_script_usage_examples_name_the_newest_release():
    """The checker's usage block named v0.1.1 after v0.1.3 was published.

    A tag that does not exist is a shape, not a release, so it is not judged:
    ``--ref v1.0.0`` shows the argument, not the current release.
    """
    tags = released_tags()
    if not tags:
        pytest.skip("no released tag in this checkout; CI fetches tags")
    newest = max(tags, key=version_key)
    named: list[str] = []
    stale: list[str] = []
    for source in sorted((ROOT / "scripts").glob("*.py")):
        for number, line in usage_examples(source):
            for tag in re.findall(r"v\d+\.\d+\.\d+", line):
                if tag not in tags:
                    continue
                named.append(tag)
                if version_key(tag) < version_key(newest):
                    stale.append(f"{source.name}:{number}: {line.strip()}")
    assert named, "no script usage example names a released tag, so this test guards nothing"
    assert not stale, (
        f"{newest} is the newest release, so a usage example must not name an older tag:\n"
        + "\n".join(stale)
    )


def test_example_release_commands_name_the_newest_release():
    """An example named v0.1.1 after v0.1.3 was published: the roadmap drifted too.

    Only a tag that exists is judged: a block may show a shape, such as the
    ``v1.0.0`` layout of a release commit, rather than a published release.
    """
    blocks = bash_blocks(ROOT / "docs" / "RELEASES.md")
    assert blocks, "no bash example in docs/RELEASES.md, so this test guards nothing"
    tags = released_tags()
    if not tags:
        pytest.skip("no released tag in this checkout; CI fetches tags")
    newest = max(tags, key=version_key)
    named: list[str] = []
    stale: list[str] = []
    for block in blocks:
        for line in block.splitlines():
            for tag in re.findall(r"v\d+\.\d+\.\d+", line):
                if tag not in tags:
                    continue
                named.append(tag)
                if version_key(tag) < version_key(newest):
                    stale.append(f"{tag} in: {line.strip()}")
    assert named, "no example names a released tag, so this test guards nothing"
    assert not stale, (
        f"{newest} is the newest release, so an example command must not name an older tag:\n"
        + "\n".join(stale)
    )


@pytest.mark.parametrize("ref", ["HEAD", "refs/heads/main"])
def test_the_checker_only_accepts_a_tag_under_refs_tags(ref):
    result = subprocess.run(
        [sys.executable, str(CHECK), ref], cwd=ROOT, capture_output=True, text=True, timeout=60
    )
    assert result.returncode == 1
    assert "not a tag name" in result.stderr or "no tag refs/tags/" in result.stderr
    assert "manifest and tagged tree agree" not in result.stdout
