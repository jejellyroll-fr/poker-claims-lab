"""Check that a release tag ships a manifest describing its tagged tree.

    python scripts/check_release_tag.py v0.1.3
    python scripts/check_release_tag.py --all
    python scripts/check_release_tag.py --record v0.1.3
    python scripts/check_release_tag.py v0.1.3 --repo /path/to/checkout

A manifest cannot contain the SHA of the commit that adds it, so a release tag
points at the commit that ships ``releases/<tag>/manifest.json`` and the
manifest describes that commit's parent. This command checks exactly that:

* the argument names a tag under ``refs/tags/`` (a branch or ``HEAD`` is refused);
* the tag is a release tag: ``vMAJOR.MINOR.PATCH``, and it names the version
  ``pyproject.toml`` declares at that tag;
* the tagged commit is reachable from ``main`` (``refs/heads/main``, else
  ``refs/remotes/origin/main``), so a release never sits on an unmerged branch;
* with ``--all``, every tag is checked and a tag whose tree has no manifest is
  an error, except the explicit ``KNOWN_WITHOUT_MANIFEST`` list;
* with ``--all``, ``releases/registry.json`` records the commit each published
  tag points at and the SHA-256 of its manifest, so a tag moved, deleted or
  replaced after publication is an error, and so is an unrecorded tag;
* ``--record <tag>`` writes or updates that tag's entry from the tag itself,
  so a published tag is never transcribed by hand, and refuses a tag that
  ``--all`` would reject, so the registry never records an unpublishable tag;
* the tag resolves, and its tree contains ``releases/<tag>/manifest.json``;
* the tagged tree ships ``releases/<tag>/RELEASE_NOTES.md`` with the six
  sections ``docs/RELEASES.md`` section 5 requires;
* the manifest names the tag and a full commit SHA;
* that SHA is the tagged commit's parent;
* the diff between the two commits is only the manifest;
* the manifest is complete for the tagged tree: every claim sheet and French
  translation present there is described, and so is every evidence file a
  sheet cites and the tree ships;
* every digest the manifest records (claim sheets, French translations,
  evidence, generated results, experiment manifest) matches the blob in the
  tagged tree, read with ``git show`` rather than from the working tree;
* the version and package name match ``pyproject.toml`` at the tag.

Standard library and the ``git`` command only: no network, no import from
``poker_claims_lab``, so an old tag can be checked from a newer checkout.

Exit status: 0 when every check passes, 1 when one fails, 2 on bad usage.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

SHA1 = re.compile(r"[0-9a-f]{40}")

#: A release tag: ``v`` and three dot-separated numbers, no leading zeros.
TAG_NAME = re.compile(r"v(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)")

#: Refs that can stand for main, tried in this order.
MAIN_REFS = ("refs/heads/main", "refs/remotes/origin/main")

#: Tags that deliberately ship no manifest. Anything not listed here must
#: contain ``releases/<tag>/manifest.json`` for ``--all`` to pass.
KNOWN_WITHOUT_MANIFEST = {
    "v0.1.0": "tagged before the manifest existed; superseded by v0.1.1",
}

#: The published-tag registry, read from main: one commit and one manifest
#: digest per tag. It is what makes a tag immutable after publication, since
#: the tag's own tree can only prove that it agrees with itself.
REGISTRY_PATH = "releases/registry.json"

#: The sections every release notes file carries (``docs/RELEASES.md``
#: section 5), in the order the policy lists them. A heading may be numbered.
NOTES_SECTIONS = (
    "Changed outcomes",
    "Corrected proofs and numbers",
    "Superseded experiments",
    "Review status",
    "Dependency and backend changes",
    "Compatibility",
)


def git(root: Path, *args: str, text: bool = True) -> str | bytes | None:
    """Standard output of ``git``, or ``None`` when the command fails."""
    result = subprocess.run(["git", *args], cwd=root, capture_output=True, text=text)
    return result.stdout if result.returncode == 0 else None


def main_ref(root: Path) -> tuple[str | None, str | None]:
    """The ref and commit that stand for main, or ``(None, None)``."""
    for ref in MAIN_REFS:
        commit = git(root, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}")
        if commit:
            return ref, str(commit).strip()
    return None, None


def manifest_files(manifest: dict) -> list[tuple[str, str]]:
    """Every ``(path, sha256)`` the manifest claims for the released content."""
    files: list[tuple[str, str]] = []
    for sheet in manifest["claims"]["sheets"]:
        files.append((sheet["path"], sheet["sha256"]))
        for translation in sheet.get("translations", []):
            files.append((translation["path"], translation["sha256"]))
        for evidence in sheet.get("evidence", []):
            if evidence.get("sha256"):
                files.append((evidence["path"], evidence["sha256"]))
    for result in manifest.get("generated_results") or []:
        files.append((result["path"], result["sha256"]))
    experiment = manifest.get("experiments")
    if experiment:
        files.append((experiment["path"], experiment["sha256"]))
    return files


def structure_problems(manifest: object) -> list[str]:
    """Shape checks that turn a malformed manifest into an error, not a crash."""
    if not isinstance(manifest, dict):
        return ["the manifest is not a JSON object"]
    problems = []
    for key in ("release", "software", "claims"):
        if not isinstance(manifest.get(key), dict):
            problems.append(f"the manifest has no {key} object")
    if problems:
        return problems
    sheets = manifest["claims"].get("sheets")
    if not isinstance(sheets, list):
        return ["the manifest has no claims.sheets list"]
    for index, sheet in enumerate(sheets):
        if not isinstance(sheet, dict) or not all(
            isinstance(sheet.get(key), str) for key in ("path", "sha256")
        ):
            problems.append(f"claims.sheets[{index}] needs a string path and sha256")
    for index, result in enumerate(manifest.get("generated_results") or []):
        if not isinstance(result, dict) or not all(
            isinstance(result.get(key), str) for key in ("path", "sha256")
        ):
            problems.append(f"generated_results[{index}] needs a string path and sha256")
    experiment = manifest.get("experiments")
    if experiment is not None and (
        not isinstance(experiment, dict)
        or not all(isinstance(experiment.get(key), str) for key in ("path", "sha256"))
    ):
        problems.append("experiments needs a string path and sha256")
    return problems


def front_matter_evidence(blob: str | bytes | None) -> list[str]:
    """Evidence paths declared in a claim sheet's TOML front matter."""
    if blob is None:
        return []
    text = blob.decode("utf-8", "replace") if isinstance(blob, bytes) else str(blob)
    lines = text.splitlines()
    if not lines or lines[0].strip() != "<!--":
        return []
    try:
        start = lines.index("+++")
        end = lines.index("+++", start + 1)
        meta = tomllib.loads("\n".join(lines[start + 1 : end]))
    except (ValueError, tomllib.TOMLDecodeError):
        return []
    values = meta.get("evidence")
    return [value for value in values if isinstance(value, str)] if isinstance(values, list) else []


def completeness_problems(root: Path, tagged: str, manifest: dict) -> list[str]:
    """Files the tagged tree ships that the manifest fails to describe.

    Sheet and translation names are derived the way ``release_manifest.py``
    derives them (``claims/<id>.md`` and ``claims/fr/<id>.md``), so the check
    does not depend on the generator being run.
    """
    listing = git(root, "ls-tree", "-r", "--name-only", tagged)
    if listing is None:
        return [f"cannot list the tree of {tagged}"]
    tree = {path for path in str(listing).splitlines() if path}
    sheets = manifest["claims"]["sheets"]
    described = {sheet["path"] for sheet in sheets}
    problems: list[str] = []
    for path in sorted(tree):
        if path.count("/") == 1 and path.startswith("claims/") and path.endswith(".md"):
            if path not in described:
                problems.append(
                    f"{path} is a claim sheet in the tagged tree, but the manifest does not describe it"
                )
    for sheet in sheets:
        path = sheet["path"]
        translation = f"claims/fr/{Path(path).stem}.md"
        listed_translations = {item.get("path") for item in sheet.get("translations") or []}
        if translation in tree and translation not in listed_translations:
            problems.append(
                f"{translation} is a translation in the tagged tree, but the manifest does not describe it"
            )
        listed_evidence = {item.get("path") for item in sheet.get("evidence") or []}
        cited = front_matter_evidence(git(root, "show", f"{tagged}:{path}"))
        for evidence in cited:
            if evidence in tree and evidence not in listed_evidence:
                problems.append(
                    f"{path} cites {evidence} as evidence, but the manifest does not describe it"
                )
    return problems


def missing_sections(text: str) -> list[str]:
    """The section 5 headings ``text`` does not have, in the policy's order."""
    headings = {
        re.sub(r"^\d+\.\s*", "", match.strip())
        for match in re.findall(r"^##\s+(.+)$", text, flags=re.MULTILINE)
    }
    return [section for section in NOTES_SECTIONS if section not in headings]


def notes_problems(root: Path, tagged: str, tag: str) -> list[str]:
    """Problems with the release notes the tagged tree ships."""
    path = f"releases/{tag}/RELEASE_NOTES.md"
    blob = git(root, "show", f"{tagged}:{path}")
    if blob is None:
        return [f"{tag} does not contain {path}"]
    return [
        f"{path} has no section {section!r} (docs/RELEASES.md section 5)"
        for section in missing_sections(str(blob))
    ]


def verify(root: Path, tag: str) -> tuple[list[str], int]:
    """Return the problems found for ``tag`` and the number of files checked."""
    problems: list[str] = []

    if not tag or tag.startswith("refs/") or tag.startswith("-"):
        return [
            f"{tag!r} is not a tag name; pass the tag under refs/tags/, for example v0.1.3"
        ], 0
    problems: list[str] = []
    if not TAG_NAME.fullmatch(tag):
        problems.append(f"{tag!r} is not a release tag of the form vMAJOR.MINOR.PATCH")

    tagged = git(root, "rev-parse", "--verify", "--quiet", f"refs/tags/{tag}^{{commit}}")
    if not tagged:
        return problems + [
            f"no tag refs/tags/{tag} in {root}; "
            "a branch, HEAD or a missing tag cannot be checked"
        ], 0
    tagged = str(tagged).strip()

    manifest_path = f"releases/{tag}/manifest.json"
    raw = git(root, "show", f"{tagged}:{manifest_path}")
    if raw is None:
        return problems + [f"{tag} does not contain {manifest_path}"], 0
    try:
        manifest = json.loads(raw)
    except json.JSONDecodeError as exc:
        return problems + [f"{manifest_path} is not JSON: {exc}"], 0

    malformed = structure_problems(manifest)
    if malformed:
        return problems + [f"{manifest_path}: {problem}" for problem in malformed], 0

    problems.extend(notes_problems(root, tagged, tag))

    release = manifest.get("release", {})
    if release.get("tag") != tag:
        problems.append(f"the manifest names tag {release.get('tag')!r}, not {tag!r}")

    pyproject = git(root, "show", f"{tagged}:pyproject.toml")
    project: dict | None = None
    if pyproject is None:
        problems.append("the tag has no pyproject.toml")
    else:
        try:
            project = tomllib.loads(str(pyproject)).get("project", {})
        except tomllib.TOMLDecodeError as exc:
            problems.append(f"pyproject.toml at the tag is not TOML: {exc}")

    version = None if project is None else project.get("version")
    if project is not None and not isinstance(version, str):
        problems.append("pyproject.toml at the tag declares no string project.version")
    elif isinstance(version, str) and tag != f"v{version}":
        problems.append(
            f"{tag} does not name the version in pyproject.toml at the tag ({version}): "
            f"a release tag for that version is v{version}"
        )

    ref, tip = main_ref(root)
    if tip is None:
        problems.append(
            "no refs/heads/main or refs/remotes/origin/main to check that "
            f"{tag} is on main; fetch main and retry"
        )
    elif git(root, "merge-base", "--is-ancestor", tagged, tip) is None:
        problems.append(f"{tag} points at {tagged}, which is not reachable from {ref}")

    described = release.get("commit") or ""
    if not SHA1.fullmatch(described):
        problems.append(f"{described!r} is not a full commit SHA")
    elif git(root, "rev-parse", "--verify", f"{described}^{{commit}}") is None:
        problems.append(
            f"described commit {described} is not in this repository "
            "(a shallow clone may have the tag without its parent: fetch full history)"
        )
    else:
        parent = git(root, "rev-parse", f"{tagged}^")
        expected = described if parent is None else str(parent).strip()
        if expected != described:
            problems.append(f"the manifest describes {described}, but {tag} parents {expected}")
        else:
            changed = str(git(root, "diff", "--name-only", described, tagged) or "").splitlines()
            if changed != [manifest_path]:
                problems.append(f"the tagged commit adds {changed or 'nothing'}, not only {manifest_path}")

    problems.extend(completeness_problems(root, tagged, manifest))

    files = manifest_files(manifest)
    for path, digest in files:
        blob = git(root, "show", f"{tagged}:{path}", text=False)
        if blob is None:
            problems.append(f"{path} is not in the tagged tree")
        elif hashlib.sha256(blob).hexdigest() != digest:  # type: ignore[arg-type]
            problems.append(f"{path} differs from the digest in the manifest")

    if project is not None:
        if release.get("version") != project.get("version"):
            problems.append(
                f"the manifest says version {release.get('version')!r}, "
                f"pyproject.toml at the tag says {project.get('version')!r}"
            )
        if manifest.get("software", {}).get("name") != project.get("name"):
            problems.append(
                f"the manifest says package {manifest.get('software', {}).get('name')!r}, "
                f"pyproject.toml at the tag says {project.get('name')!r}"
            )

    return problems, len(files)


def registry_problems(root: Path, tags: list[str]) -> list[str]:
    """Compare the tags of this repository with the recorded publications.

    The registry lives on main, not in the tagged tree: a tag can only prove
    that it agrees with itself, so a tag deleted and recreated at another
    consistent commit is invisible without a record written before the push.
    """
    ref, tip = main_ref(root)
    source, where = (tip, ref) if tip else ("HEAD", "HEAD")
    raw = git(root, "show", f"{source}:{REGISTRY_PATH}")
    if raw is None:
        return [f"no {REGISTRY_PATH} at {where}: every published tag must be recorded there"]
    try:
        registry = json.loads(raw)
    except json.JSONDecodeError as exc:
        return [f"{REGISTRY_PATH} is not JSON: {exc}"]
    releases = registry.get("releases") if isinstance(registry, dict) else None
    if not isinstance(releases, list):
        return [f"{REGISTRY_PATH} has no releases list"]

    problems: list[str] = []
    recorded: set[str] = set()
    for index, entry in enumerate(releases):
        if not isinstance(entry, dict) or not all(
            isinstance(entry.get(key), str) for key in ("tag", "commit")
        ):
            problems.append(f"{REGISTRY_PATH} releases[{index}] needs a string tag and commit")
            continue
        digest = entry.get("manifest_sha256")
        if digest is not None and not isinstance(digest, str):
            problems.append(
                f"{REGISTRY_PATH} releases[{index}] needs a string manifest_sha256 or null"
            )
            continue
        tag = entry["tag"]
        recorded.add(tag)
        if tag not in tags:
            problems.append(f"{REGISTRY_PATH} records {tag}, which is not a tag in this repository")
            continue
        commit = git(root, "rev-parse", "--verify", "--quiet", f"refs/tags/{tag}^{{commit}}")
        commit = "" if commit is None else str(commit).strip()
        if commit != entry["commit"]:
            problems.append(
                f"{tag} points at {commit or 'nothing'}, but {REGISTRY_PATH} records "
                f"{entry['commit']}: the tag moved after publication"
            )
            continue
        blob = git(root, "show", f"{commit}:releases/{tag}/manifest.json", text=False)
        if blob is None:
            if digest is not None:
                problems.append(
                    f"{REGISTRY_PATH} records a manifest digest for {tag}, which ships no manifest"
                )
        elif digest is None:
            problems.append(
                f"{REGISTRY_PATH} records no manifest_sha256 for {tag}, which ships a manifest"
            )
        elif hashlib.sha256(blob).hexdigest() != digest:  # type: ignore[arg-type]
            problems.append(f"{tag}'s manifest differs from the digest in {REGISTRY_PATH}")
    for tag in tags:
        if tag not in recorded:
            problems.append(
                f"{tag} is not recorded in {REGISTRY_PATH}: every published tag must be"
            )
    return problems


def verify_one(root: Path, tag: str) -> tuple[list[str], int]:
    """What ``--all`` reports for one tag, exceptions included."""
    if tag in KNOWN_WITHOUT_MANIFEST:
        in_tree = git(
            root, "ls-tree", "-r", "--name-only", tag, "--", f"releases/{tag}/manifest.json"
        )
        if in_tree:
            return [f"{tag} is listed as shipping no manifest, but its tree contains one"], 0
        return [], 0
    return verify(root, tag)


def all_tags(root: Path) -> list[str] | None:
    """Every tag under ``refs/tags/``, or ``None`` when git cannot list them."""
    listing = git(root, "for-each-ref", "--format=%(refname:short)", "refs/tags/")
    return None if listing is None else sorted(str(listing).split())


def verify_all(root: Path) -> tuple[list[str], list[str], int, int]:
    """Check every tag; return problems, report lines, verified and total counts."""
    tags = all_tags(root)
    if tags is None:
        return [f"cannot list tags in {root}"], [], 0, 0
    problems: list[str] = []
    lines: list[str] = []
    verified = 0
    for tag in tags:
        tag_problems, checked = verify_one(root, tag)
        if tag_problems:
            problems.extend(tag_problems)
        elif tag in KNOWN_WITHOUT_MANIFEST:
            lines.append(f"{tag}: no manifest ({KNOWN_WITHOUT_MANIFEST[tag]})")
        else:
            verified += 1
            lines.append(f"{tag}: manifest and tagged tree agree on {checked} files")
    for tag in KNOWN_WITHOUT_MANIFEST:
        if tag not in tags:
            problems.append(f"{tag} is listed as shipping no manifest, but no such tag exists")
    problems.extend(registry_problems(root, tags))
    return problems, lines, verified, len(tags)


def record(root: Path, tag: str) -> int:
    """Write or update ``tag`` in the registry; return the exit status.

    A tag that ``--all`` would reject is never recorded: the registry must not
    name a release that the hook refuses to publish.
    """
    problems, _ = verify_one(root, tag)
    if problems:
        for problem in problems:
            print(f"error: {problem}", file=sys.stderr)
        return 1
    commit = str(git(root, "rev-parse", f"refs/tags/{tag}^{{commit}}", text=True) or "").strip()
    blob = git(root, "show", f"{commit}:releases/{tag}/manifest.json", text=False)
    digest = None if blob is None else hashlib.sha256(blob).hexdigest()  # type: ignore[arg-type]

    path = root / REGISTRY_PATH
    registry: dict = {"registry_version": 1, "releases": []}
    if path.exists():
        try:
            registry = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            print(f"error: {REGISTRY_PATH} is not JSON: {exc}", file=sys.stderr)
            return 1
        if not isinstance(registry, dict) or not isinstance(registry.get("releases"), list):
            print(f"error: {REGISTRY_PATH} has no releases list", file=sys.stderr)
            return 1

    releases = [
        entry
        for entry in registry["releases"]
        if not (isinstance(entry, dict) and entry.get("tag") == tag)
    ]
    releases.append({"tag": tag, "commit": commit, "manifest_sha256": digest})
    releases.sort(key=lambda entry: str(entry.get("tag")))
    text = json.dumps(
        {"registry_version": registry.get("registry_version", 1), "releases": releases},
        indent=2,
        sort_keys=True,
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text + "\n", encoding="utf-8")

    state = "no manifest" if digest is None else f"manifest sha256 {digest}"
    print(f"recorded {tag} at {commit} ({state}) in {REGISTRY_PATH}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify that release tags ship the manifests that describe them."
    )
    parser.add_argument(
        "tag", nargs="?", help="release tag under refs/tags/, for example v0.1.3"
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="check every tag; a tag without a manifest fails unless it is a listed exception",
    )
    parser.add_argument(
        "--record",
        metavar="TAG",
        help="write or update TAG in releases/registry.json from the tag itself",
    )
    parser.add_argument("--repo", default=".", help="repository root (default: current directory)")
    args = parser.parse_args(argv)

    modes = [bool(args.all), bool(args.tag), bool(args.record)]
    if sum(modes) > 1:
        parser.error("pass one of a tag, --all or --record TAG")
    if not any(modes):
        parser.error("pass a tag, --all or --record TAG")

    root = Path(args.repo).resolve()
    if args.record:
        return record(root, args.record)
    if args.all:
        problems, lines, verified, total = verify_all(root)
        for line in lines:
            print(line)
    else:
        problems, checked = verify(root, args.tag)
        if not problems:
            print(f"{args.tag}: manifest and tagged tree agree on {checked} files")
    if problems:
        for problem in problems:
            print(f"error: {problem}", file=sys.stderr)
        return 1
    if args.all:
        print(f"checked {total} tags: {verified} verified, {total - verified} known without a manifest")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
