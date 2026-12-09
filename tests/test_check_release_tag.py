"""Negative tests for ``scripts/check_release_tag.py``.

Each test builds a small repository in ``tmp_path``, breaks exactly one
invariant of the checker and asserts both the exit status and the message.
The project's own tags are never touched, so a failure here cannot weaken the
checks that run against the real releases.
"""

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_release_tag  # noqa: E402

CHECK = ROOT / "scripts" / "check_release_tag.py"
HOOK = ROOT / "hooks" / "pre-push"
PUSHED = ROOT / "scripts" / "check_pushed_tag.sh"
CUT = ROOT / "scripts" / "cut_release.sh"
MANIFEST = ROOT / "scripts" / "release_manifest.py"
CI = ROOT / ".github" / "workflows" / "ci.yml"
TAG = "v9.9.9"
REGISTRY = "releases/registry.json"

#: Release notes with the six sections ``docs/RELEASES.md`` section 5 requires.
NOTES = """# {tag} — test release

## 1. Changed outcomes

None.

## 2. Corrected proofs and numbers

None.

## 3. Superseded experiments

None.

## 4. Review status

Every sheet is unreviewed.

## 5. Dependency and backend changes

None.

## 6. Compatibility

Manifest version 1.
"""

#: Every git call runs with local identity and signing off, so the tests do not
#: depend on the machine's git configuration.
GIT = [
    "git",
    "-c",
    "user.name=Release Test",
    "-c",
    "user.email=release@example.invalid",
    "-c",
    "commit.gpgsign=false",
    "-c",
    "tag.gpgsign=false",
    "-c",
    "init.defaultBranch=main",
]


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        [*GIT, *args], cwd=repo, check=True, capture_output=True, text=True
    ).stdout.strip()


def main_commit() -> str:
    """The commit main points at in this checkout, as a branch or as CI fetches it.

    CI checks out a tag with a detached HEAD, so the checkout has no
    ``refs/heads/main`` there; the workflow fetches main as
    ``refs/remotes/origin/main`` instead.
    """
    for ref in ("refs/heads/main", "refs/remotes/origin/main"):
        found = subprocess.run(
            [*GIT, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        if found.returncode == 0:
            return found.stdout.strip()
    raise AssertionError("this checkout has no main: fetch it before running these tests")


def write(repo: Path, path: str, text: str) -> Path:
    target = repo / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    return target


def commit(repo: Path, message: str) -> str:
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", message)
    return git(repo, "rev-parse", "HEAD")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest_for(repo: Path, described: str, version: str = "9.9.9") -> dict:
    return {
        "manifest_version": 1,
        "release": {
            "tag": TAG,
            "commit": described,
            "version": version,
            "dirty": False,
            "ref": TAG,
            "source": "working tree",
        },
        "software": {"name": "poker-claims-lab"},
        "claims": {
            "sheets": [
                {
                    "id": "A-001",
                    "path": "claims/A-001.md",
                    "sha256": digest(repo / "claims" / "A-001.md"),
                }
            ]
        },
    }


def content_repo(
    tmp_path: Path, version: str = "9.9.9", notes: str | None = NOTES
) -> tuple[Path, str]:
    """A repository whose first commit is the content the manifest describes.

    The project version is the one ``TAG`` names, so the tag policy passes and
    each test breaks exactly the invariant it is about. The commit also ships
    the release notes, since the tagged commit adds only the manifest.
    """
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    write(repo, "pyproject.toml", f'[project]\nname = "poker-claims-lab"\nversion = "{version}"\n')
    write(repo, "claims/A-001.md", "# A-001\n")
    if notes is not None:
        write(repo, f"releases/{TAG}/RELEASE_NOTES.md", notes.format(tag=TAG))
    return repo, commit(repo, "content")


def add_manifest(
    repo: Path,
    described: str,
    manifest: dict | str | None = None,
    extra: tuple[str, ...] = (),
    tag: str = TAG,
) -> str:
    if manifest is None:
        manifest = manifest_for(repo, described)
    text = manifest if isinstance(manifest, str) else json.dumps(manifest, indent=2)
    write(repo, f"releases/{tag}/manifest.json", text)
    for name in extra:
        write(repo, name, "extra\n")
    tagged = commit(repo, "add release manifest")
    git(repo, "tag", tag, tagged)
    return tagged


def run(repo: Path, tag: str = TAG) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(CHECK), tag, "--repo", str(repo)],
        capture_output=True,
        text=True,
        timeout=60,
    )


def run_all(repo: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(CHECK), "--all", "--repo", str(repo)],
        capture_output=True,
        text=True,
        timeout=60,
    )


def run_record(repo: Path, tag: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(CHECK), "--record", tag, "--repo", str(repo)],
        capture_output=True,
        text=True,
        timeout=60,
    )


def hook_checkout(tmp_path: Path, *tags: str) -> Path:
    """A throwaway repository shaped like a checkout: checker, .venv and tags."""
    repo, content = content_repo(tmp_path)
    (repo / "scripts").mkdir(parents=True)
    shutil.copy(CHECK, repo / "scripts" / CHECK.name)
    (repo / ".venv" / "bin").mkdir(parents=True)
    (repo / ".venv" / "bin" / "python").symlink_to(sys.executable)
    for tag in tags:
        git(repo, "tag", tag, content)
    return repo


def run_hook(repo: Path, remote: str, *lines: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["sh", str(HOOK), remote, "https://example.invalid/repo.git"],
        cwd=repo,
        input="".join(f"{line}\n" for line in lines),
        capture_output=True,
        text=True,
        timeout=60,
    )


def publishable_checkout(tmp_path: Path) -> tuple[Path, Path]:
    """A checkout with the hook installed, wired to an empty bare remote."""
    repo = hook_checkout(tmp_path)
    # --all expects the tag known to ship no manifest, and the hook runs --all.
    git(repo, "tag", "v0.1.0", git(repo, "rev-parse", "HEAD"))
    # Uncommitted support files, so the manifest commit holds only the manifest.
    (repo / ".git" / "info" / "exclude").write_text(".venv/\nhooks/\nscripts/\n")
    (repo / "hooks").mkdir()
    shutil.copy(HOOK, repo / "hooks" / HOOK.name)
    git(repo, "config", "core.hooksPath", "hooks")
    # The registry is written on main before the push, so the hook's --all reads
    # it from there rather than from the tagged tree.
    record_tags(repo)
    return repo, add_remote(repo, "origin")


def add_remote(repo: Path, name: str) -> Path:
    """Add an empty bare repository as a remote and return its path."""
    bare = repo.parent / f"{name}.git"
    git(repo.parent, "init", "-q", "--bare", str(bare))
    git(repo, "remote", "add", name, str(bare))
    return bare


def remote_branches(bare: Path) -> list[str]:
    listing = git(bare, "for-each-ref", "--format=%(refname:short)", "refs/heads")
    return listing.split() if listing else []


def push(
    repo: Path,
    *tags: str,
    branches: tuple[str, ...] = (),
    remote: str = "origin",
    delete: bool = False,
    env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess:
    refspecs = [f"refs/tags/{tag}" for tag in tags]
    refspecs += [f"refs/heads/{branch}:refs/heads/{branch}" for branch in branches]
    return subprocess.run(
        [*GIT, "push", *(["--delete"] if delete else []), remote, *refspecs],
        cwd=repo,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )


def manifest_digest(repo: Path, commit: str, tag: str) -> str | None:
    """The SHA-256 of the manifest ``commit`` ships for ``tag``, or ``None``."""
    blob = subprocess.run(
        [*GIT, "show", f"{commit}:releases/{tag}/manifest.json"],
        cwd=repo,
        capture_output=True,
    )
    return hashlib.sha256(blob.stdout).hexdigest() if blob.returncode == 0 else None


def registry_entry(repo: Path, tag: str) -> dict:
    """What a correct ``releases/registry.json`` holds for ``tag``."""
    commit = git(repo, "rev-parse", f"refs/tags/{tag}^{{commit}}")
    return {"tag": tag, "commit": commit, "manifest_sha256": manifest_digest(repo, commit, tag)}


def registry_entries(repo: Path) -> list[dict]:
    return [registry_entry(repo, tag) for tag in sorted(git(repo, "tag", "--list").split())]


def write_registry(repo: Path, *entries: dict) -> str:
    text = json.dumps({"registry_version": 1, "releases": list(entries)}, indent=2) + "\n"
    write(repo, REGISTRY, text)
    return commit(repo, "record the published tags")


def record_tags(repo: Path) -> str:
    """Record every tag of the repository as published, as a release does."""
    return write_registry(repo, *registry_entries(repo))


def remote_tags(bare: Path) -> list[str]:
    return git(bare, "tag", "--list").split()


def run_pushed_check(repo: Path, tag: str = TAG) -> subprocess.CompletedProcess:
    # The checkout has no .venv, so name the interpreter the tests run on.
    return subprocess.run(
        ["sh", str(PUSHED), tag],
        cwd=repo,
        env={**os.environ, "PYTHON": sys.executable},
        capture_output=True,
        text=True,
        timeout=60,
    )


def push_ready(tmp_path: Path) -> Path:
    """A clone with the pushed-tag script in place and ``TAG`` tagged."""
    repo, content = content_repo(tmp_path)
    git(repo, "tag", "v0.1.0", content)
    add_manifest(repo, content)
    # Uncommitted support files, so the tagged commit holds only the manifest.
    (repo / ".git" / "info" / "exclude").write_text(".venv/\nscripts/\n")
    (repo / "scripts").mkdir()
    shutil.copy(CHECK, repo / "scripts" / CHECK.name)
    shutil.copy(PUSHED, repo / "scripts" / PUSHED.name)
    return repo


def publish(repo: Path, *tags: str) -> None:
    """Record ``tags`` on main with --record, then fetch main like CI does."""
    for tag in tags:
        assert run_record(repo, tag).returncode == 0
    commit(repo, "record the published tags")
    git(repo, "update-ref", "refs/remotes/origin/main", git(repo, "rev-parse", "HEAD"))


def test_a_wrong_parent_commit_is_reported(tmp_path):
    repo, content = content_repo(tmp_path)
    write(repo, "unrelated.txt", "unrelated\n")
    commit(repo, "an unrelated change")
    add_manifest(repo, content)

    result = run(repo)

    assert result.returncode == 1
    assert "the manifest describes" in result.stderr
    assert "parents" in result.stderr
    assert "manifest and tagged tree agree" not in result.stdout


def test_an_extra_file_in_the_manifest_commit_is_reported(tmp_path):
    repo, content = content_repo(tmp_path)
    add_manifest(repo, content, extra=("extra.txt",))

    result = run(repo)

    assert result.returncode == 1
    assert "extra.txt" in result.stderr
    assert f"not only releases/{TAG}/manifest.json" in result.stderr


def test_a_wrong_digest_is_reported(tmp_path):
    repo, content = content_repo(tmp_path)
    manifest = manifest_for(repo, content)
    manifest["claims"]["sheets"][0]["sha256"] = "0" * 64
    add_manifest(repo, content, manifest=manifest)

    result = run(repo)

    assert result.returncode == 1
    assert "claims/A-001.md differs from the digest in the manifest" in result.stderr


@pytest.mark.parametrize(
    ("manifest", "message"),
    [
        ("{not json", "is not JSON"),
        ({"manifest_version": 1}, "has no claims object"),
        (
            {
                "manifest_version": 1,
                "release": {"tag": TAG, "commit": "0" * 40, "version": "0.1.0"},
                "software": {"name": "poker-claims-lab"},
                "claims": {"sheets": [{"id": "A-001"}]},
            },
            "claims.sheets[0] needs a string path and sha256",
        ),
    ],
)
def test_an_invalid_manifest_is_reported(tmp_path, manifest, message):
    repo, content = content_repo(tmp_path)
    add_manifest(repo, content, manifest=manifest)

    result = run(repo)

    assert result.returncode == 1
    assert message in result.stderr
    assert "Traceback" not in result.stderr


def test_a_moved_tag_is_reported(tmp_path):
    repo, content = content_repo(tmp_path)
    add_manifest(repo, content)
    write(repo, "later.txt", "later\n")
    later = commit(repo, "later change")
    git(repo, "tag", "-f", TAG, later)

    result = run(repo)

    assert result.returncode == 1
    assert "the manifest describes" in result.stderr
    assert "parents" in result.stderr


def test_a_tag_name_outside_the_pattern_is_reported(tmp_path):
    repo, content = content_repo(tmp_path)
    add_manifest(repo, content, tag="v9.9")

    result = run(repo, tag="v9.9")

    assert result.returncode == 1
    assert "'v9.9' is not a release tag of the form vMAJOR.MINOR.PATCH" in result.stderr


def test_a_tag_that_does_not_name_the_project_version_is_reported(tmp_path):
    repo, content = content_repo(tmp_path, version="0.2.0")
    manifest = manifest_for(repo, content, version="0.2.0")
    add_manifest(repo, content, manifest=manifest)

    result = run(repo)

    assert result.returncode == 1
    assert f"{TAG} does not name the version in pyproject.toml at the tag (0.2.0)" in result.stderr
    assert "a release tag for that version is v0.2.0" in result.stderr


def test_a_tag_off_main_is_reported(tmp_path):
    repo, content = content_repo(tmp_path)
    git(repo, "checkout", "-q", "-b", "side")
    add_manifest(repo, content)

    result = run(repo)

    assert result.returncode == 1
    assert f"{TAG} points at" in result.stderr
    assert "is not reachable from refs/heads/main" in result.stderr
    assert "manifest and tagged tree agree" not in result.stdout


def test_a_repository_without_main_is_reported(tmp_path):
    repo, content = content_repo(tmp_path)
    git(repo, "branch", "-m", "trunk")
    add_manifest(repo, content)

    result = run(repo)

    assert result.returncode == 1
    assert (
        "no refs/heads/main or refs/remotes/origin/main to check that "
        f"{TAG} is on main; fetch main and retry"
    ) in result.stderr


def test_a_sheet_missing_from_the_manifest_is_reported(tmp_path):
    repo, content = content_repo(tmp_path)
    write(repo, "claims/B-001.md", "# B-001\n")
    content = commit(repo, "a second sheet")
    add_manifest(repo, content)

    result = run(repo)

    assert result.returncode == 1
    assert "claims/B-001.md is a claim sheet in the tagged tree" in result.stderr


def test_a_translation_missing_from_the_manifest_is_reported(tmp_path):
    repo, content = content_repo(tmp_path)
    write(repo, "claims/fr/A-001.md", "# A-001 (fr)\n")
    content = commit(repo, "a translation")
    add_manifest(repo, content)

    result = run(repo)

    assert result.returncode == 1
    assert "claims/fr/A-001.md is a translation in the tagged tree" in result.stderr


def test_evidence_cited_by_a_sheet_must_be_described(tmp_path):
    repo, content = content_repo(tmp_path)
    write(
        repo,
        "claims/A-001.md",
        '<!--\n+++\nid = "A-001"\nevidence = ["examples/proof.py"]\n+++\n-->\n',
    )
    write(repo, "examples/proof.py", "print('proof')\n")
    content = commit(repo, "content with cited evidence")
    add_manifest(repo, content)

    result = run(repo)

    assert result.returncode == 1
    assert "claims/A-001.md cites examples/proof.py as evidence" in result.stderr


def test_evidence_listed_but_absent_from_the_tree_is_reported(tmp_path):
    repo, content = content_repo(tmp_path)
    manifest = manifest_for(repo, content)
    manifest["claims"]["sheets"][0]["evidence"] = [
        {"path": "examples/missing.py", "sha256": "0" * 64}
    ]
    add_manifest(repo, content, manifest=manifest)

    result = run(repo)

    assert result.returncode == 1
    assert "examples/missing.py is not in the tagged tree" in result.stderr


def test_a_shallow_clone_cannot_be_checked(tmp_path):
    repo, content = content_repo(tmp_path)
    add_manifest(repo, content)
    shallow = tmp_path / "shallow"
    subprocess.run(
        ["git", "clone", "-q", "--depth=1", repo.as_uri(), str(shallow)],
        check=True,
        capture_output=True,
    )

    result = run(shallow)

    assert result.returncode == 1
    assert "shallow clone" in result.stderr


def test_the_committed_registry_is_exactly_what_record_writes(tmp_path):
    """The CI step compares bytes, so the committed file has to be canonical."""
    repo = tmp_path / "repo"
    # No checkout: --record reads the tags through git and writes one file, and
    # the project's working tree is left alone.
    git(ROOT, "clone", "--quiet", "--no-checkout", "--shared", str(ROOT), str(repo))
    # A clone copies branches only, and a checkout detached at a tag has none:
    # give the clone the remote-tracking ref the workflow's fetch creates.
    git(repo, "update-ref", "refs/remotes/origin/main", main_commit())
    tags = git(ROOT, "tag", "--list").split()
    assert tags, "no tag to compare, so this test would pass on an empty registry"
    for tag in tags:
        result = subprocess.run(
            [sys.executable, str(CHECK), "--record", tag, "--repo", str(repo)],
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert result.returncode == 0, result.stderr

    # The registry is committed on main after the tag is cut, so a checkout
    # detached at a tag carries the tagged tree's copy, which lacks its own
    # entry: compare with main's committed file, the one the tag check reads.
    committed = subprocess.run(
        [*GIT, "show", f"{main_commit()}:{REGISTRY}"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    written = (repo / REGISTRY).read_text(encoding="utf-8")
    assert written == committed

    # Spelled out as well as compared, so a reader sees the shape the byte
    # comparison depends on: sorted keys, two-space indent, one final newline.
    registry = json.loads(committed)
    assert list(registry) == ["registry_version", "releases"]
    assert committed == json.dumps(registry, indent=2, sort_keys=True) + "\n"
    entries = registry["releases"]
    assert all(list(entry) == ["commit", "manifest_sha256", "tag"] for entry in entries)
    names = [entry["tag"] for entry in entries]
    assert names == sorted(names)
    assert names == tags


def test_record_writes_the_entries_a_registry_needs(tmp_path):
    repo, content = content_repo(tmp_path)
    git(repo, "tag", "v0.1.0", content)
    tagged = add_manifest(repo, content)

    assert run_record(repo, "v0.1.0").returncode == 0
    result = run_record(repo, TAG)

    assert result.returncode == 0, result.stderr
    releases = json.loads((repo / REGISTRY).read_text(encoding="utf-8"))["releases"]
    assert releases == [
        {"tag": "v0.1.0", "commit": content, "manifest_sha256": None},
        {"tag": TAG, "commit": tagged, "manifest_sha256": manifest_digest(repo, tagged, TAG)},
    ]
    # The written file is what --all accepts, once it is committed on main.
    commit(repo, "record the published tags")
    assert run_all(repo).returncode == 0


def test_record_replaces_a_wrong_entry(tmp_path):
    repo, content = content_repo(tmp_path)
    add_manifest(repo, content)
    write_registry(repo, {**registry_entry(repo, TAG), "manifest_sha256": "0" * 64})

    result = run_record(repo, TAG)

    assert result.returncode == 0, result.stderr
    releases = json.loads((repo / REGISTRY).read_text(encoding="utf-8"))["releases"]
    assert releases == [registry_entry(repo, TAG)]


def test_record_refuses_a_tag_that_does_not_verify(tmp_path):
    repo, content = content_repo(tmp_path)
    add_manifest(repo, content)
    record_tags(repo)
    before = (repo / REGISTRY).read_bytes()
    git(repo, "tag", "v8.8.8", content)

    result = run_record(repo, "v8.8.8")

    assert result.returncode == 1
    assert "v8.8.8 does not contain releases/v8.8.8/manifest.json" in result.stderr
    assert (repo / REGISTRY).read_bytes() == before


def test_record_refuses_a_tag_that_does_not_exist(tmp_path):
    repo, content = content_repo(tmp_path)

    result = run_record(repo, TAG)

    assert result.returncode == 1
    assert f"no tag refs/tags/{TAG}" in result.stderr
    assert not (repo / REGISTRY).exists()


def test_all_requires_the_published_tag_registry(tmp_path):
    repo, content = content_repo(tmp_path)
    add_manifest(repo, content)

    result = run_all(repo)

    assert result.returncode == 1
    assert f"no {REGISTRY} at refs/heads/main" in result.stderr
    assert "every published tag must be recorded" in result.stderr


def test_all_reports_a_tag_that_is_not_recorded(tmp_path):
    repo, content = content_repo(tmp_path)
    git(repo, "tag", "v0.1.0", content)
    add_manifest(repo, content)
    write_registry(repo, registry_entry(repo, "v0.1.0"))

    result = run_all(repo)

    assert result.returncode == 1
    assert f"{TAG} is not recorded in {REGISTRY}" in result.stderr


def test_all_reports_a_tag_moved_after_publication(tmp_path):
    repo, content = content_repo(tmp_path)
    add_manifest(repo, content)
    published = git(repo, "rev-parse", f"refs/tags/{TAG}^{{commit}}")
    record_tags(repo)
    write(repo, "later.txt", "later\n")
    git(repo, "tag", "-f", TAG, commit(repo, "a later change"))

    result = run_all(repo)

    assert result.returncode == 1
    assert f"{TAG} points at" in result.stderr
    assert f"but {REGISTRY} records {published}" in result.stderr
    assert "the tag moved after publication" in result.stderr


def test_all_reports_a_manifest_digest_that_does_not_match_the_registry(tmp_path):
    repo, content = content_repo(tmp_path)
    add_manifest(repo, content)
    write_registry(repo, {**registry_entry(repo, TAG), "manifest_sha256": "0" * 64})

    result = run_all(repo)

    assert result.returncode == 1
    assert f"{TAG}'s manifest differs from the digest in {REGISTRY}" in result.stderr


def test_all_reports_a_recorded_tag_that_no_longer_exists(tmp_path):
    repo, content = content_repo(tmp_path)
    add_manifest(repo, content)
    write_registry(
        repo,
        registry_entry(repo, TAG),
        {"tag": "v7.7.7", "commit": "1" * 40, "manifest_sha256": None},
    )

    result = run_all(repo)

    assert result.returncode == 1
    assert f"{REGISTRY} records v7.7.7, which is not a tag in this repository" in result.stderr


@pytest.mark.parametrize(
    ("tag", "changes", "message"),
    [
        (TAG, {"manifest_sha256": None}, f"records no manifest_sha256 for {TAG}"),
        ("v8.8.8", {"manifest_sha256": "0" * 64}, "records a manifest digest for v8.8.8"),
    ],
    ids=["manifest without a digest", "digest without a manifest"],
)
def test_all_reports_a_registry_entry_with_the_wrong_manifest_state(
    tmp_path, tag, changes, message
):
    repo, content = content_repo(tmp_path)
    add_manifest(repo, content)
    git(repo, "tag", "v8.8.8", content)
    entries = [
        {**entry, **changes} if entry["tag"] == tag else entry
        for entry in registry_entries(repo)
    ]
    write_registry(repo, *entries)

    result = run_all(repo)

    assert result.returncode == 1
    assert message in result.stderr


def test_a_tag_missing_its_release_notes_is_reported(tmp_path):
    repo, content = content_repo(tmp_path, notes=None)
    add_manifest(repo, content)

    result = run(repo)

    assert result.returncode == 1
    assert f"{TAG} does not contain releases/{TAG}/RELEASE_NOTES.md" in result.stderr
    assert "manifest and tagged tree agree" not in result.stdout


def test_release_notes_missing_a_section_are_reported(tmp_path):
    repo, content = content_repo(
        tmp_path, notes=NOTES.replace("## 4. Review status", "## 4. Review state")
    )
    add_manifest(repo, content)

    result = run(repo)

    assert result.returncode == 1
    assert (
        f"releases/{TAG}/RELEASE_NOTES.md has no section 'Review status'" in result.stderr
    )
    assert "manifest and tagged tree agree" not in result.stdout


def policy_headings() -> list[str]:
    """The headings ``docs/RELEASES.md`` section 5 lists, in its order."""
    heading = "## 5. Release notes policy"
    text = (ROOT / "docs" / "RELEASES.md").read_text(encoding="utf-8")
    parts = text.split(heading, 1)
    assert len(parts) == 2, (
        f"docs/RELEASES.md has no heading {heading!r}: this test reads the release "
        "notes policy from that section, so keep the heading or update this test"
    )
    policy = parts[1].split("\n## ", 1)[0]
    return [
        re.sub(r"^\d+\.\s+\*\*(.+?)\.?\*\*.*$", r"\1", line).strip()
        for line in policy.splitlines()
        if re.match(r"^\d+\.\s+\*\*", line)
    ]


def test_the_checker_requires_the_sections_the_policy_lists():
    """The checker keeps its own copy of section 5; this test holds them equal.

    It must judge an old tag by the policy of that tag, not by today's doc, so
    it cannot read the doc when it runs. The copy is compared here instead: a
    section added to the doc fails this test, not a release cut months later.
    """
    assert policy_headings() == list(check_release_tag.NOTES_SECTIONS)


def test_every_release_notes_file_has_the_sections_the_policy_requires():
    """The tag check sees the notes once tagged; this one sees them before."""
    notes = sorted((ROOT / "releases").glob("*/RELEASE_NOTES.md"))
    assert notes, "no release notes in releases/, so this test guards nothing"
    problems = [
        f"{path.relative_to(ROOT)} has no section {section!r}"
        for path in notes
        for section in check_release_tag.missing_sections(path.read_text(encoding="utf-8"))
    ]
    assert not problems, "\n".join(problems)


FENCE = re.compile(r"^\s*(```|~~~)")
INLINE_CODE = re.compile(r"(`+)(?:(?!\1).)+?\1", re.DOTALL)
INLINE_LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)\)")
REFERENCE_LINK = re.compile(r"!?\[[^\]]*\]\[([^\]]+)\]")
REFERENCE_DEFINITION = re.compile(r"^ {0,3}\[([^\]]+)\]:\s*<?([^\s>]+)>?", re.MULTILINE)


def prose(text: str) -> str:
    """The text without its code blocks or code spans, so an example is no link."""
    kept, fence = [], None
    for line in text.splitlines():
        marker = FENCE.match(line)
        if marker and fence in (None, marker.group(1)):
            fence = None if fence else marker.group(1)
        elif fence is None:
            kept.append(line)
    return INLINE_CODE.sub(" ", "\n".join(kept))


def markdown_links(path: Path) -> tuple[list[str], list[str]]:
    """The relative targets in ``path``, and the reference labels it never defines.

    A fenced or inline example is no link, so it is skipped. A reference-style
    link resolves through its ``[ref]: path`` line; a label with no such line
    renders as text, so it must not pass unseen.
    """
    text = prose(path.read_text(encoding="utf-8"))
    defined = {
        label.strip().casefold(): target
        for label, target in REFERENCE_DEFINITION.findall(text)
    }
    references = [label.strip() for label in REFERENCE_LINK.findall(text)]
    targets = INLINE_LINK.findall(text) + [
        defined[label.casefold()] for label in references if label.casefold() in defined
    ]
    return (
        [
            target
            for target in targets
            if not target.startswith(("http:", "https:", "mailto:", "#", "/"))
        ],
        [label for label in references if label.casefold() not in defined],
    )


def documentation() -> list[Path]:
    """Every markdown file whose relative links must resolve: docs and notes."""
    return sorted((ROOT / "docs").rglob("*.md")) + sorted(
        (ROOT / "releases").glob("*/RELEASE_NOTES.md")
    )


def test_every_relative_link_in_the_documentation_points_at_a_file_that_exists():
    """A moved doc or sheet must not leave a broken link anywhere in docs/."""
    parsed = [(path, *markdown_links(path)) for path in documentation()]
    assert any(links for _, links, _ in parsed), (
        "no relative link in docs/ or the release notes, so this test guards nothing"
    )
    problems = [
        f"{path.relative_to(ROOT)} links to {target!r}, which does not exist"
        for path, links, _ in parsed
        for target in links
        if not (path.parent / target.split("#", 1)[0]).exists()
    ] + [
        f"{path.relative_to(ROOT)} uses the reference {label!r}, which no [label]: path"
        " line defines, so it renders as text and not as a link"
        for path, _, undefined in parsed
        for label in undefined
    ]
    assert not problems, "\n".join(problems)


def test_the_link_extractor_skips_examples_and_resolves_reference_links(tmp_path):
    """No doc has a fenced link or a reference link today, so test the rule here."""
    note = tmp_path / "NOTE.md"
    note.write_text(
        "```\nrun [x](fenced.sh) now\n```\n"
        "See [the ledger][ledger] and [an undefined one][gone], and the example\n"
        "`[x](span.sh)` in a sentence.\n"
        "\n[ledger]: ../docs/REVIEW_LEDGER.md\n",
        encoding="utf-8",
    )

    assert markdown_links(note) == (["../docs/REVIEW_LEDGER.md"], ["gone"])


def test_all_reports_an_unlisted_tag_without_a_manifest(tmp_path):
    repo, content = content_repo(tmp_path)
    add_manifest(repo, content)
    git(repo, "tag", "v1.0.0", content)
    record_tags(repo)

    result = run_all(repo)

    assert result.returncode == 1
    assert "v1.0.0 does not contain releases/v1.0.0/manifest.json" in result.stderr


def test_all_honours_the_listed_exception(tmp_path):
    repo, content = content_repo(tmp_path)
    git(repo, "tag", "v0.1.0", content)
    add_manifest(repo, content)
    record_tags(repo)

    result = run_all(repo)

    assert result.returncode == 0, result.stderr
    assert "v0.1.0: no manifest" in result.stdout
    assert f"{TAG}: manifest and tagged tree agree" in result.stdout


def test_all_rejects_a_listed_tag_that_gained_a_manifest(tmp_path):
    repo, content = content_repo(tmp_path)
    write(repo, "releases/v0.1.0/manifest.json", "{}\n")
    git(repo, "tag", "v0.1.0", commit(repo, "backfill an old manifest"))
    record_tags(repo)

    result = run_all(repo)

    assert result.returncode == 1
    assert "v0.1.0 is listed as shipping no manifest, but its tree contains one" in result.stderr


def test_all_rejects_a_listed_tag_that_no_longer_exists(tmp_path):
    repo, content = content_repo(tmp_path)
    add_manifest(repo, content)
    record_tags(repo)

    result = run_all(repo)

    assert result.returncode == 1
    assert "v0.1.0 is listed as shipping no manifest, but no such tag exists" in result.stderr


def cut_ready(tmp_path: Path) -> tuple[Path, Path]:
    """A checkout ready to cut ``TAG``: hook installed, remote, script in place."""
    repo, bare = publishable_checkout(tmp_path)
    for script in (CUT, MANIFEST):
        shutil.copy(script, repo / "scripts" / script.name)
    # release_manifest.py reads the TOML front matter of every sheet; the other
    # tests never build one, so this fixture gives A-001 its block.
    write(repo, "claims/A-001.md", '<!--\n+++\nid = "A-001"\n+++\n-->\n')
    # The script runs the test suite before it tags, so the fixture ships one
    # passing test: enough for pytest to exit 0.
    write(repo, "tests/test_smoke.py", "def test_smoke():\n    assert True\n")
    commit(repo, "give the sheet its front matter")
    return repo, bare


#: The commands ``cut_release.sh`` must run before it creates the tag, in the
#: order it runs them. A release cut from a tree that fails is not a release.
CHECKS_BEFORE_THE_TAG = (
    'run "$python" -m poker_claims_lab check',
    'run "$python" scripts/check_release_tag.py --all',
    'run "$python" -m pytest',
)


def script_commands(script: Path) -> list[str]:
    """The command lines of a shell script, in order, with no blank or comment."""
    return [
        line.strip()
        for line in script.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]


def steps_of_the_cut() -> list[str]:
    """The command lines cut_release.sh runs, between its two step markers.

    A comment or a blank line is not a step. ``run`` is the only way a command
    gets executed, so this list is also the list a dry run prints.
    """
    lines = CUT.read_text(encoding="utf-8").splitlines()
    start = lines.index("# steps begin")
    end = lines.index("# steps end")
    return [
        line.strip()
        for line in lines[start + 1 : end]
        if line.strip() and not line.strip().startswith("#")
    ]


#: The commands the preflight may open, and only these: each one only reads.
#: A git call carries its subcommand, so a writing one is not on the list.
READ_ONLY_COMMANDS = {
    "[",
    "cd",
    "echo",
    "fail",
    "git ls-remote",
    "git rev-parse",
    "git status",
    "set",
    "shift",
}
#: Words that open no command of their own.
KEYWORDS = {"do", "done", "elif", "else", "esac", "fi", "if", "then"}
#: Where a command starts: a keyword, an operator, a substitution, the line.
#: A word stops at ``$``, so the ``git`` of ``branch=$(git ...)`` is reached.
STARTS = re.compile(
    r"(?:\bthen\b|\belse\b|\belif\b|\bif\b|\bdo\b|\|\||&&|;|\$\(|^)"
    r"\s*([^\s;|&()$]+)"
)
#: A quoted message holds no command, so it comes off before the search. Text
#: with a ``$`` stays: it may wrap a substitution, whose commands must be seen.
NO_MESSAGES = re.compile(r'"[^"$]*"|\'[^\'$]*\'')
#: A redirection that writes a file, unlike ``>/dev/null`` and ``2>&1``.
WRITES = re.compile(r">(?!\s*/dev/null|&\d)")


def preflight_lines() -> list[tuple[int, str]]:
    """The lines of the preflight, numbered, before the first step marker.

    Comments, blanks and function bodies are left out: a body runs only where a
    step calls it, so it cannot change anything before the plan is printed.
    """
    lines = CUT.read_text(encoding="utf-8").splitlines()
    kept = []
    in_body = False
    for number, line in enumerate(lines[: lines.index("# steps begin")], start=1):
        text = line.strip()
        if text == "}":
            in_body = False
        elif in_body or not text or text.startswith("#"):
            continue
        elif re.fullmatch(r"[A-Za-z_]\w*\(\) \{", text):
            in_body = True
        else:
            kept.append((number, text))
    return kept


def preflight_commands() -> list[tuple[str, int, str]]:
    """(command, line number, line) for every command the preflight opens."""
    found = []
    for number, line in preflight_lines():
        plain = NO_MESSAGES.sub("", line)
        for match in STARTS.finditer(plain):
            word = match.group(1)
            if word in KEYWORDS or "=" in word:
                continue
            if word == "git":
                rest = plain[match.end(1) :].split()
                word = "git " + rest[0] if rest else word
            found.append((word, number, line))
    return found


def test_every_step_of_the_release_cut_goes_through_run():
    """A step outside ``run`` would be missing from the dry run's plan.

    ``--dry-run`` prints a step by running it with ``run`` inert, so there is
    one list of steps, not two. The cut is therefore the marked region, and
    nothing that changes the repository may sit outside it: the preflight above
    only reads, and one summary line below reports the cut.
    """
    lines = CUT.read_text(encoding="utf-8").splitlines()
    steps = steps_of_the_cut()
    assert steps, "the step markers hold no command: update this test"
    stray = [line for line in steps if not line.startswith(("run ", "announce "))]
    assert not stray, (
        "a step of the cut does not go through run, so a dry run omits it:\n"
        + "\n".join(stray)
    )
    # The push is the last thing the cut does.
    assert steps[-1] == 'run git push "$remote" "refs/tags/$tag" "refs/heads/$branch"'
    # The preflight runs in a dry run too, so it may not open a command that
    # writes: that write would happen while the plan prints and would not be
    # in the plan. Anything else belongs in the steps, where both modes pass.
    commands = preflight_commands()
    unlisted = [item for item in commands if item[0] not in READ_ONLY_COMMANDS]
    assert not unlisted, (
        f"the preflight of scripts/cut_release.sh:{unlisted[0][1]} opens "
        f"{unlisted[0][0]!r}, which is not a read-only command "
        f"({', '.join(sorted(READ_ONLY_COMMANDS))}):\n    {unlisted[0][2]}\n"
        "move it to the steps, or add it to READ_ONLY_COMMANDS if it only reads"
    )
    redirected = [
        item
        for item in preflight_lines()
        if WRITES.search(NO_MESSAGES.sub("", item[1]))
    ]
    assert not redirected, (
        f"the preflight of scripts/cut_release.sh:{redirected[0][0]} redirects "
        f"into a file, which writes while a dry run prints:\n    {redirected[0][1]}"
    )
    # And one line alone follows the markers: the report the real cut prints.
    after = [
        line.strip()
        for line in lines[lines.index("# steps end") + 1 :]
        if line.strip() and not line.strip().startswith("#")
    ]
    assert after == [
        '[ "$dry_run" = 1 ] || echo "cut $tag: tag and $branch pushed to $remote"'
    ]


def test_the_release_script_creates_the_tag_after_the_checks_and_the_tests():
    """The tag is what publishes the tree, so nothing may move it earlier.

    Read as text rather than run, so the test says which line is out of place
    instead of only that the cut failed.
    """
    commands = script_commands(CUT)
    creating = [number for number, line in enumerate(commands) if line.startswith('run git tag "')]
    assert creating, "cut_release.sh no longer creates the tag: update this test"
    tag = creating[0]
    for command in CHECKS_BEFORE_THE_TAG:
        runs = [number for number, line in enumerate(commands) if line == command]
        assert runs, f"cut_release.sh no longer runs {command}"
        assert runs[0] < tag, (
            f"cut_release.sh creates the tag at command {tag + 1} "
            f"before it runs {command} at {runs[0] + 1}: the checks and the tests "
            "must finish first, or a tree that fails is tagged"
        )


def run_cut(
    repo: Path,
    tag: str = TAG,
    extra_env: dict[str, str] | None = None,
    dry_run: bool = False,
) -> subprocess.CompletedProcess:
    # The script commits, so the identity comes from the environment, and the
    # checkout has no .venv for it to prefer.
    return subprocess.run(
        ["sh", "scripts/cut_release.sh", *(["--dry-run"] if dry_run else []), tag],
        cwd=repo,
        env={
            **os.environ,
            "PYTHON": sys.executable,
            "GIT_AUTHOR_NAME": "Release Test",
            "GIT_AUTHOR_EMAIL": "release@example.invalid",
            "GIT_COMMITTER_NAME": "Release Test",
            "GIT_COMMITTER_EMAIL": "release@example.invalid",
            **(extra_env or {}),
        },
        capture_output=True,
        text=True,
        timeout=120,
    )


#: A sheet whose front matter is not valid TOML, so the claim check rejects it
#: before it looks at any value. It replaces A-001, the sheet the fixture
#: writes: the check reads the sheets in name order, so a second sheet would
#: never be reached.
BROKEN_SHEET = """<!--
+++
id = "A-001"
outcome = "unterminated
+++
-->
"""


def claim_ready(tmp_path: Path) -> tuple[Path, Path]:
    """A checkout whose claim check reads this tree, and rejects the sheet.

    The checker finds the repository from the location of the package, so the
    checkout gets its own copy of the package and ``PYTHONPATH`` points the
    check at that copy; without it the check would read the tree the tests run
    from. The copy is excluded from git, so the tree stays clean for the cut.
    """
    repo, bare = cut_ready(tmp_path)
    shutil.copytree(
        ROOT / "src" / "poker_claims_lab",
        repo / "src" / "poker_claims_lab",
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    exclude = repo / ".git" / "info" / "exclude"
    exclude.write_text(exclude.read_text(encoding="utf-8") + "src/\n", encoding="utf-8")
    write(repo, "claims/A-001.md", BROKEN_SHEET)
    commit(repo, "a sheet the claim check rejects")
    return repo, bare


def test_the_release_script_dry_run_prints_the_whole_cut_and_changes_nothing(tmp_path):
    repo, bare = cut_ready(tmp_path)
    head = git(repo, "rev-parse", "HEAD")
    tags = git(repo, "tag", "--list")

    result = run_cut(repo, dry_run=True)

    assert result.returncode == 0
    assert (
        f"dry run: {TAG} from main, pushed to origin. "
        "Nothing runs and nothing changes." in result.stdout
    )
    # The plan is the whole cut, in order: the three checks, then the tag, the
    # manifest, its commit, the tag move, the record entry, its commit, the push.
    printed = [line for line in result.stdout.splitlines() if re.match(r"^\s*\d+\. ", line)]
    assert [line.split(". ", 1)[1] for line in printed] == [
        f"{sys.executable} -m poker_claims_lab check",
        f"{sys.executable} scripts/check_release_tag.py --all",
        f"{sys.executable} -m pytest",
        f"git tag {TAG}",
        f"{sys.executable} scripts/release_manifest.py --ref {TAG} "
        f"--out releases/{TAG}/manifest.json",
        f"git add releases/{TAG}/manifest.json",
        f"git commit -q -m 'Add the {TAG} manifest'",
        f"git tag -f {TAG}",
        f"{sys.executable} scripts/check_release_tag.py --record {TAG}",
        "git add releases/registry.json",
        f"git commit -q -m 'Record {TAG}'",
        "git push origin refs/tags/v9.9.9 refs/heads/main",
    ]
    # Nothing ran, and the plan is not a second list: one line per step of the cut.
    assert "running the claim checks" not in result.stdout
    assert "claim sheets valid" not in result.stdout
    assert len(printed) == sum(1 for step in steps_of_the_cut() if step.startswith("run "))
    # Nothing exists: the same commit, the same tags, a clean tree, no manifest
    # and nothing on the remote.
    assert git(repo, "rev-parse", "HEAD") == head
    assert git(repo, "tag", "--list") == tags
    assert git(repo, "status", "--porcelain") == ""
    assert not (repo / "releases" / TAG / "manifest.json").exists()
    assert remote_tags(bare) == []


def test_the_release_script_refuses_a_tree_whose_claim_checks_fail(tmp_path):
    repo, bare = claim_ready(tmp_path)

    result = run_cut(repo, extra_env={"PYTHONPATH": str(repo / "src")})

    assert result.returncode != 0
    assert "running the claim checks" in result.stdout
    # The check ran on this tree and rejected the sheet.
    assert "invalid TOML front matter" in result.stderr
    # The cut stopped there: the tag check and the tests never ran.
    assert "running the tag checks" not in result.stdout
    assert "running the test suite" not in result.stdout
    # Nothing was created: no tag here, nothing on the remote, no commit.
    assert TAG not in git(repo, "tag", "--list").split()
    assert remote_tags(bare) == []
    assert git(repo, "status", "--porcelain") == ""


def test_the_release_script_refuses_a_tag_check_that_fails(tmp_path):
    repo, bare = cut_ready(tmp_path)
    # A tag with no manifest and no registry entry: --all reports it.
    git(repo, "tag", "v8.8.8", git(repo, "rev-parse", "HEAD"))

    result = run_cut(repo)

    assert result.returncode != 0
    assert "running the tag checks" in result.stdout
    assert "v8.8.8 does not contain releases/v8.8.8/manifest.json" in result.stderr
    # The cut stopped there: the tests never ran, so pytest was not the cause.
    assert "running the test suite" not in result.stdout
    # Nothing was created: no tag here, nothing on the remote, no commit.
    assert TAG not in git(repo, "tag", "--list").split()
    assert remote_tags(bare) == []
    assert git(repo, "status", "--porcelain") == ""


def test_the_release_script_cuts_a_tag_end_to_end(tmp_path):
    repo, bare = cut_ready(tmp_path)

    result = run_cut(repo)

    assert result.returncode == 0, result.stderr
    assert f"cut {TAG}: tag and main pushed to origin" in result.stdout
    # The tag and the entry travelled together, through the hook.
    assert remote_tags(bare) == [TAG]
    assert remote_branches(bare) == ["main"]
    assert "checked 2 tags" in result.stdout + result.stderr
    # The checks and the tests ran before the tag was created.
    assert "running the claim checks" in result.stdout
    assert "running the test suite" in result.stdout
    # The tag verifies on its own: manifest, notes and parent commit.
    assert run(repo).returncode == 0
    pushed = json.loads(git(bare, "show", f"main:{REGISTRY}"))
    assert pushed["releases"] == registry_entries(repo)


def test_the_release_script_refuses_a_tree_whose_tests_fail(tmp_path):
    repo, bare = cut_ready(tmp_path)
    write(repo, "tests/test_failing.py", "def test_fails():\n    assert False\n")
    commit(repo, "a test that fails")

    result = run_cut(repo)

    assert result.returncode != 0
    # Nothing was created: no tag here, nothing on the remote.
    assert git(repo, "tag", "--list") == "v0.1.0"
    assert remote_tags(bare) == []


def test_the_release_script_refuses_a_dirty_tree(tmp_path):
    repo, bare = cut_ready(tmp_path)
    write(repo, "claims/A-002.md", "# A-002\n")

    result = run_cut(repo)

    assert result.returncode == 1
    assert "error: the working tree is not clean, and the manifest describes a commit" in result.stderr
    # Nothing was created: no tag here, nothing on the remote.
    assert git(repo, "tag", "--list") == "v0.1.0"
    assert remote_tags(bare) == []


def test_the_release_script_refuses_a_tag_that_already_exists(tmp_path):
    repo, bare = cut_ready(tmp_path)
    git(repo, "tag", TAG, git(repo, "rev-parse", "HEAD"))

    result = run_cut(repo)

    assert result.returncode == 1
    assert f"error: tag {TAG} already exists here" in result.stderr
    assert remote_tags(bare) == []


def test_the_release_script_refuses_a_tag_already_on_the_remote(tmp_path):
    repo, bare = cut_ready(tmp_path)
    git(repo, "tag", TAG, git(repo, "rev-parse", "HEAD"))
    git(repo, "push", "--no-verify", "origin", f"refs/tags/{TAG}")
    git(repo, "tag", "-d", TAG)

    result = run_cut(repo)

    assert result.returncode == 1
    assert f"error: origin already has tag {TAG}" in result.stderr


def test_the_release_script_refuses_a_tag_without_release_notes(tmp_path):
    repo, bare = cut_ready(tmp_path)

    result = run_cut(repo, "v9.9.10")

    assert result.returncode == 1
    assert (
        "error: releases/v9.9.10/RELEASE_NOTES.md is missing: "
        "write the notes of section 5 first"
    ) in result.stderr
    assert remote_tags(bare) == []


def test_a_tag_pushed_with_its_entry_passes(tmp_path):
    repo = push_ready(tmp_path)
    publish(repo, "v0.1.0", TAG)

    result = run_pushed_check(repo)

    assert result.returncode == 0, result.stderr
    assert f"recorded {TAG} at" in result.stdout
    assert "checked 2 tags" in result.stdout


def test_the_pushed_tag_check_reports_an_entry_missing_from_main(tmp_path):
    repo = push_ready(tmp_path)
    publish(repo, "v0.1.0")

    result = run_pushed_check(repo)

    assert result.returncode == 1
    assert f"origin/main does not hold the entry --record writes for {TAG}" in result.stderr
    assert "checked 2 tags" not in result.stdout


def test_the_pushed_tag_check_reports_a_digest_main_no_longer_holds(tmp_path):
    repo = push_ready(tmp_path)
    publish(repo, "v0.1.0", TAG)
    # Main keeps the digest of a tag that moved: only the value differs, so the
    # comparison fails on the entry and not on the formatting of the file.
    recorded = (repo / REGISTRY).read_text(encoding="utf-8")
    stale = recorded.replace(registry_entry(repo, TAG)["manifest_sha256"], "0" * 64)
    assert stale != recorded
    write(repo, REGISTRY, stale)
    commit(repo, "a digest main still holds")
    git(repo, "update-ref", "refs/remotes/origin/main", git(repo, "rev-parse", "HEAD"))

    result = run_pushed_check(repo)

    assert result.returncode == 1
    assert f"origin/main does not hold the entry --record writes for {TAG}" in result.stderr


def test_the_pushed_tag_check_refuses_a_tag_that_does_not_verify(tmp_path):
    repo = push_ready(tmp_path)
    publish(repo, "v0.1.0")
    git(repo, "tag", "v8.8.8", git(repo, "rev-parse", "HEAD"))

    result = run_pushed_check(repo, "v8.8.8")

    assert result.returncode == 1
    assert "v8.8.8 does not contain releases/v8.8.8/manifest.json" in result.stderr


def test_the_pushed_tag_check_refuses_a_clone_without_main(tmp_path):
    repo = push_ready(tmp_path)
    publish(repo, "v0.1.0", TAG)
    git(repo, "update-ref", "-d", "refs/remotes/origin/main")

    result = run_pushed_check(repo)

    assert result.returncode == 1
    assert "error: no refs/remotes/origin/main: fetch main before checking a pushed tag" in result.stderr


def test_the_pushed_tag_check_refuses_a_main_without_a_registry(tmp_path):
    repo = push_ready(tmp_path)
    git(repo, "update-ref", "refs/remotes/origin/main", git(repo, "rev-parse", "HEAD"))

    result = run_pushed_check(repo)

    assert result.returncode == 1
    assert (
        "error: refs/remotes/origin/main ships no releases/registry.json: "
        "no tag is recorded there"
    ) in result.stderr


def step_run(workflow: str, name: str) -> str:
    """The ``run: |`` block of the step called ``name``, dedented.

    Read from the file rather than copied here, so the test runs the commands
    CI runs and cannot drift from them.
    """
    lines = workflow.splitlines()
    start = next(
        number for number, line in enumerate(lines) if line.strip() == f"- name: {name}"
    )
    for number in range(start, len(lines)):
        if lines[number].strip() == "run: |":
            indent = len(lines[number]) - len(lines[number].lstrip()) + 2
            body: list[str] = []
            for line in lines[number + 1 :]:
                if line.strip() and len(line) - len(line.lstrip()) < indent:
                    break
                body.append(line[indent:])
            return "\n".join(body).rstrip() + "\n"
    raise AssertionError(f"no block run kept by the step {name!r}")


def test_the_ci_step_accepts_a_tag_that_predates_the_script(tmp_path):
    """The step never runs before the first tag push; this is that run."""
    block = step_run(CI.read_text(encoding="utf-8"), "The pushed tag is recorded on main")
    repo = tmp_path / "ci"
    git(ROOT, "clone", "--quiet", "--no-hardlinks", str(ROOT), str(repo))
    # A clone copies branches only, and the checkout below drops main: the
    # workflow fetches it as a remote-tracking ref, so the clone stands in for
    # that step as well.
    git(repo, "update-ref", "refs/remotes/origin/main", main_commit())
    tags = git(repo, "tag", "--list").split()
    assert "v0.1.0" in tags, "the known-without-manifest case is what this test starts from"
    # v0.1.1 predates the script and the --record mode, so the tagged tree is
    # exactly the case that made the step fail while the registry was right.
    in_tree = git(
        repo, "ls-tree", "-r", "--name-only", "refs/tags/v0.1.1", "--", "scripts/check_pushed_tag.sh"
    )
    assert not in_tree, "v0.1.1 now ships the script, so pick an older tag"
    git(repo, "checkout", "--quiet", "--detach", "refs/tags/v0.1.1")
    git(repo, "update-ref", "-d", "refs/heads/main")
    runner = tmp_path / "runner"
    runner.mkdir()

    result = subprocess.run(
        ["bash", "-eo", "pipefail", "-c", block],
        cwd=repo,
        env={
            **os.environ,
            "RUNNER_TEMP": str(runner),
            "GITHUB_REF_NAME": "v0.1.1",
            "PYTHON": sys.executable,
        },
        capture_output=True,
        text=True,
        timeout=120,
    )

    assert result.returncode == 0, result.stderr
    assert "recorded v0.1.1 at" in result.stdout
    assert (
        f"checked {len(tags)} tags: {len(tags) - 1} verified, 1 known without a manifest"
        in result.stdout
    )
    # Neither tree is left dirty: the tag checkout is only read, and main's
    # copy of the registry survives the re-recording byte for byte.
    assert git(repo, "status", "--porcelain") == ""
    assert git(runner / "main", "status", "--porcelain") == ""


def test_ci_re_records_a_pushed_tag_on_one_python_version():
    workflow = CI.read_text(encoding="utf-8")

    assert PUSHED.is_file()
    assert 'tags: ["v*"]' in workflow
    # Main's tree, not the tagged tree: a tag cut before the script existed has
    # no copy of it and no checker that knows --record.
    assert (
        'git worktree add --quiet --detach "$RUNNER_TEMP/main" refs/remotes/origin/main'
        in workflow
    )
    assert 'cd "$RUNNER_TEMP/main"' in workflow
    assert 'sh scripts/check_pushed_tag.sh "$GITHUB_REF_NAME"' in workflow
    # One version runs it: the --all step above covers the tag on all three.
    assert (
        "if: startsWith(github.ref, 'refs/tags/') && matrix.python-version == '3.13'"
        in workflow
    )
    # No second workflow: a tag push must not pay for another checkout.
    assert not (ROOT / ".github" / "workflows" / "release-registry.yml").exists()


def test_the_pre_push_hook_refuses_a_tag_that_does_not_verify(tmp_path):
    repo = hook_checkout(tmp_path, TAG)
    head = git(repo, "rev-parse", "HEAD")

    result = run_hook(repo, "origin", f"refs/tags/{TAG} {head} refs/tags/{TAG} {'0' * 40}")

    assert result.returncode == 1
    assert f"{TAG} does not contain releases/{TAG}/manifest.json" in result.stderr


@pytest.mark.parametrize(
    ("remote", "line"),
    [
        ("origin", "refs/heads/main {head} refs/heads/main {zero}"),
        ("upstream", "refs/tags/v9.9.9 {head} refs/tags/v9.9.9 {zero}"),
        ("origin", "refs/tags/v9.9.9 {zero} refs/tags/v9.9.9 {head}"),
    ],
    ids=["branch to origin", "tag to another remote", "tag deletion"],
)
def test_the_pre_push_hook_ignores_a_push_that_publishes_no_tag_to_origin(tmp_path, remote, line):
    repo = hook_checkout(tmp_path)
    head = git(repo, "rev-parse", "HEAD")

    result = run_hook(repo, remote, line.format(head=head, zero="0" * 40))

    assert (result.returncode, result.stdout, result.stderr) == (0, "", "")


def test_a_verifying_tag_survives_a_real_push(tmp_path):
    repo, bare = publishable_checkout(tmp_path)
    add_manifest(repo, git(repo, "rev-parse", "HEAD"))
    record_tags(repo)

    result = push(repo, TAG)

    assert result.returncode == 0, result.stderr
    # The report proves the hook ran inside the real push rather than being
    # absent from the hooks path.
    assert "checked 2 tags" in result.stdout + result.stderr
    assert remote_tags(bare) == [TAG]


def test_the_documented_recipe_publishes_a_tag_through_the_hook(tmp_path):
    repo, bare = publishable_checkout(tmp_path)
    add_manifest(repo, git(repo, "rev-parse", "HEAD"))
    branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD")

    # Section 3 of docs/RELEASES.md, in order and with nothing added: record the
    # tag with the command it prints, commit the entry, push both together.
    recorded = subprocess.run(
        [sys.executable, "scripts/check_release_tag.py", "--record", TAG],
        cwd=repo,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert recorded.returncode == 0, recorded.stderr
    commit(repo, "record the published tags")

    result = push(repo, TAG, branches=(branch,))

    assert result.returncode == 0, result.stderr
    # The report proves the hook ran inside the real push, not around it.
    assert "checked 2 tags" in result.stdout + result.stderr
    assert remote_tags(bare) == [TAG]
    assert remote_branches(bare) == [branch]
    # The entry the push carried is the one --record wrote, digest included.
    pushed = json.loads(git(bare, "show", f"{branch}:{REGISTRY}"))
    assert pushed["releases"] == registry_entries(repo)


def test_a_tag_that_does_not_verify_never_reaches_the_remote(tmp_path):
    repo, bare = publishable_checkout(tmp_path)
    git(repo, "tag", TAG, git(repo, "rev-parse", "HEAD"))

    result = push(repo, TAG)

    assert result.returncode != 0
    assert f"refusing to push refs/tags/{TAG}" in result.stderr
    assert remote_tags(bare) == []


def test_every_tag_of_one_push_is_named_in_the_refusal(tmp_path):
    repo, bare = publishable_checkout(tmp_path)
    head = git(repo, "rev-parse", "HEAD")
    tags = (TAG, "v9.9.10")
    for tag in tags:
        git(repo, "tag", tag, head)

    result = push(repo, *tags)

    assert result.returncode != 0
    refusal = next(
        line for line in result.stderr.splitlines() if line.startswith("pre-push: refusing")
    )
    assert all(f"refs/tags/{tag}" in refusal for tag in tags)
    assert remote_tags(bare) == []


def test_a_tag_pushed_to_another_remote_is_not_checked(tmp_path):
    repo, bare = publishable_checkout(tmp_path)
    upstream = add_remote(repo, "upstream")
    git(repo, "tag", TAG, git(repo, "rev-parse", "HEAD"))

    result = push(repo, TAG, remote="upstream")

    assert result.returncode == 0, result.stderr
    assert remote_tags(upstream) == [TAG]
    # The same tag going to origin is still refused, so the remote name decided.
    assert push(repo, TAG).returncode != 0
    assert remote_tags(bare) == []


def test_deleting_a_tag_on_origin_is_not_checked(tmp_path):
    repo, bare = publishable_checkout(tmp_path)
    git(repo, "tag", TAG, git(repo, "rev-parse", "HEAD"))
    # A tag that cannot verify, put on the remote without the hook, so --all
    # would still fail if it ran.
    git(repo, "push", "--no-verify", "origin", f"refs/tags/{TAG}")
    assert remote_tags(bare) == [TAG]

    result = push(repo, TAG, delete=True)

    assert result.returncode == 0, result.stderr
    assert remote_tags(bare) == []
    # The tag itself is still refused, so the hook is wired and was skipped.
    assert push(repo, TAG).returncode != 0


def test_a_branch_pushed_with_a_tag_is_ignored_by_the_hook(tmp_path):
    repo, bare = publishable_checkout(tmp_path)
    head = git(repo, "rev-parse", "HEAD")
    git(repo, "branch", "feature", head)
    git(repo, "tag", TAG, head)

    result = push(repo, TAG, branches=("feature",))

    assert result.returncode != 0
    refusal = next(
        line for line in result.stderr.splitlines() if line.startswith("pre-push: refusing")
    )
    # The tag travelled with the branch and was checked; the branch was not.
    assert f"refs/tags/{TAG}" in refusal
    assert "refs/heads/feature" not in refusal
    assert remote_tags(bare) == []
    assert remote_branches(bare) == []


def test_the_hook_refuses_when_the_interpreter_cannot_read_tomllib(tmp_path):
    repo, bare = publishable_checkout(tmp_path)
    # A tag that verifies, so only the interpreter pre-check can refuse it.
    add_manifest(repo, git(repo, "rev-parse", "HEAD"))
    # The hook prefers .venv/bin/python; drop it so PATH decides instead.
    (repo / ".venv" / "bin" / "python").unlink()
    stub = write(
        tmp_path,
        "bin/python3",
        "#!/bin/sh\n# Like Python 3.10 and older: no tomllib.\nexit 1\n",
    )
    stub.chmod(0o755)
    env = {**os.environ, "PATH": f"{stub.parent}{os.pathsep}{os.environ['PATH']}"}

    result = push(repo, TAG, env=env)

    assert result.returncode == 1
    assert (
        "pre-push: python3 cannot read pyproject.toml (Python 3.11+ is required)"
        in result.stderr
    )
    assert remote_tags(bare) == []

