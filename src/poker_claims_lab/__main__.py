"""Command line: ``python -m poker_claims_lab list|check|render``."""

from __future__ import annotations

import argparse
import sys

from .claims import ClaimFormatError, load_claims, repo_root, validate


def _cmd_list() -> int:
    claims = load_claims()
    width = max(len(c.id) for c in claims)
    for c in claims:
        print(f"{c.id:<{width}}  {c.status:<14}  {c.review:<11}  {c.title}")
    return 0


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
    from .render import stale_sheets

    for path in stale_sheets(root / "claims"):
        print(f"{path.name}: header out of date, run `python -m poker_claims_lab render`", file=sys.stderr)
        failed = True
    if not failed:
        print(f"{len(claims)} claim sheets valid")
    return 1 if failed else 0


def _cmd_render() -> int:
    from .render import render_all

    changed = render_all(repo_root() / "claims")
    for path in changed:
        print(f"rendered {path.name}")
    print(f"{len(changed)} sheet(s) updated")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="poker_claims_lab")
    parser.add_argument("command", choices=["list", "check", "render"])
    args = parser.parse_args(argv)
    return {"list": _cmd_list, "check": _cmd_check, "render": _cmd_render}[args.command]()


if __name__ == "__main__":
    raise SystemExit(main())
