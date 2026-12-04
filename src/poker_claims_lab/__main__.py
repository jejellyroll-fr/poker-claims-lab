"""Command line: ``python -m poker_claims_lab list|check``."""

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
    if not failed:
        print(f"{len(claims)} claim sheets valid")
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="poker_claims_lab")
    parser.add_argument("command", choices=["list", "check"])
    args = parser.parse_args(argv)
    return _cmd_list() if args.command == "list" else _cmd_check()


if __name__ == "__main__":
    raise SystemExit(main())
