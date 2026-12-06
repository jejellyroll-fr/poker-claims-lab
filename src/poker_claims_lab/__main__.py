"""Command line: ``python -m poker_claims_lab list|check|render|link``."""

from __future__ import annotations

import argparse
import sys

from .claims import ClaimFormatError, load_claims, repo_root, validate


def _cmd_list() -> int:
    claims = load_claims()
    width = max(len(c.id) for c in claims)
    for c in claims:
        print(f"{c.id:<{width}}  {c.outcome:<14}  {c.maturity:<12}  {c.review:<11}  {c.title}")
    return 0


def _cmd_review() -> int:
    """Review state of every sheet, and ledger rows that point at nothing."""
    from .claims import ledger_records

    root = repo_root()
    claims = load_claims(root / "claims")
    records = ledger_records(root)
    width = max(len(c.id) for c in claims)
    for c in claims:
        rows = records.get(c.id, [])
        states = ", ".join(sorted({r["state"] for r in rows})) or "missing from the ledger"
        print(f"{c.id:<{width}}  {c.outcome:<14}  {c.maturity:<12}  {c.review:<11}  {states}")
    unknown = sorted(set(records) - {c.id for c in claims})
    for claim_id in unknown:
        print(f"{claim_id}: ledger row for a sheet that does not exist", file=sys.stderr)
    reviewed = sum(1 for c in claims if c.review == "reviewed")
    print(f"{reviewed}/{len(claims)} sheet(s) independently reviewed")
    return 1 if unknown else 0


def _cmd_check() -> int:
    root = repo_root()
    try:
        claims = load_claims(root / "claims")
    except ClaimFormatError as exc:
        print(exc, file=sys.stderr)
        return 1
    failed = False
    ids = [c.id for c in claims]
    for dup in sorted({i for i in ids if ids.count(i) > 1}):
        print(f"duplicate id {dup}", file=sys.stderr)
        failed = True
    for claim in claims:
        for problem in validate(claim, root):
            print(f"{claim.id}: {problem}", file=sys.stderr)
            failed = True
    from .glossary import glossary_problems
    from .render import stale_files, translation_problems

    try:
        for path in stale_files(root):
            print(f"{path.relative_to(root)}: out of date, run `python -m poker_claims_lab render`", file=sys.stderr)
            failed = True
        for problem in translation_problems(root) + glossary_problems(root):
            print(problem, file=sys.stderr)
            failed = True
    except ClaimFormatError as exc:
        print(exc, file=sys.stderr)
        failed = True
    if not failed:
        print(f"{len(claims)} claim sheets valid")
    return 1 if failed else 0


def _cmd_render() -> int:
    from .render import render_all

    root = repo_root()
    changed = render_all(root)
    for path in changed:
        print(f"rendered {path.relative_to(root)}")
    print(f"{len(changed)} file(s) updated")
    return 0


def _cmd_link() -> int:
    from .glossary import link_all
    from .render import render_all

    root = repo_root()
    done = link_all(root)
    for path, ids in done.items():
        print(f"linked {path.relative_to(root)}: {', '.join(ids)}")
    render_all(root)  # the glossaries' usage tables follow the new links
    print(f"{len(done)} file(s) linked to the glossary")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="poker_claims_lab")
    parser.add_argument("command", choices=["list", "check", "render", "link", "review"])
    args = parser.parse_args(argv)
    commands = {
        "list": _cmd_list,
        "check": _cmd_check,
        "render": _cmd_render,
        "link": _cmd_link,
        "review": _cmd_review,
    }
    return commands[args.command]()


if __name__ == "__main__":
    raise SystemExit(main())
