"""Entry point: python -m harness <command>."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .core import (
    ROOT,
    bundle,
    check_container,
    check_mandates,
    check_roster,
    check_room,
    render,
    Report,
    smoke,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m harness", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="run gates 1, 2, 3-files and 4 offline")
    p_check.add_argument("--room", type=Path, default=None)
    p_check.add_argument("--root", type=Path, default=ROOT)

    p_lint = sub.add_parser("lint", help="mandate genericity only")
    p_lint.add_argument("--root", type=Path, default=ROOT)

    p_room = sub.add_parser("room", help="room log shape only")
    p_room.add_argument("--room", type=Path, default=None)
    p_room.add_argument("--root", type=Path, default=ROOT)

    p_smoke = sub.add_parser("smoke", help="start the scaffold service and read /health")
    p_smoke.add_argument("--port", type=int, default=8710)

    p_bundle = sub.add_parser("bundle", help="copy the evidence bundle into dist/")
    p_bundle.add_argument("--out", type=Path, default=None)

    args = parser.parse_args(argv)

    if args.command == "check":
        report = Report()
        room = args.room or (args.root / "room" / "messages.jsonl")
        for part in (
            check_roster(args.root),
            check_room(room, args.root),
            check_mandates(args.root),
            check_container(args.root),
        ):
            report.results.extend(part.results)
        sys.stdout.write(render(report))
        return 0 if report.ok else 1

    if args.command == "lint":
        report = check_mandates(args.root)
        sys.stdout.write(render(report))
        return 0 if report.ok else 1

    if args.command == "room":
        room = args.room or (args.root / "room" / "messages.jsonl")
        report = check_room(room, args.root)
        sys.stdout.write(render(report))
        return 0 if report.ok else 1

    if args.command == "smoke":
        report = smoke(port=args.port)
        sys.stdout.write(render(report))
        return 0 if report.ok else 1

    if args.command == "bundle":
        out = bundle(outdir=args.out)
        print(f"evidence bundle: {out}")
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
