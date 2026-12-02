"""Command line interface: heading-outline FILE..."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import Outline, outline


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="heading-outline", description="Show and check HTML heading outlines."
    )
    p.add_argument("--version", action="version", version=f"heading-outline {__version__}")
    p.add_argument("files", nargs="+", help="HTML files, directories (recursive), or - for stdin")
    p.add_argument("--tree", action="store_true", help="print the outline tree")
    p.add_argument("--json", action="store_true")
    p.add_argument("--strict", action="store_true", help="fail on warnings too")
    p.add_argument("--max-length", type=int, default=70, help="max H1/H2 length (default 70)")
    p.add_argument("--allow-multiple-h1", action="store_true")
    args = p.parse_args(argv)
    results: dict[str, Outline] = {}
    files: list[str] = []
    for f in args.files:
        if f != "-" and Path(f).is_dir():
            files += [
                str(x) for x in sorted(Path(f).rglob("*")) if x.suffix.lower() in (".html", ".htm")
            ]
        else:
            files.append(f)
    for f in files:
        try:
            html = (
                sys.stdin.read()
                if f == "-"
                else Path(f).read_text(encoding="utf-8", errors="replace")
            )
        except OSError as exc:
            print(f"heading-outline: {exc}", file=sys.stderr)
            return 2
        results[f] = outline(html, args.max_length, args.allow_multiple_h1)
    if args.json:
        print(json.dumps({k: v.as_dict() for k, v in results.items()}, indent=2))
    else:
        for k, o in results.items():
            print(
                f"{k}: {len(o.headings)} heading(s), {o.errors} error(s), {o.warnings} warning(s)"
            )
            if args.tree and o.headings:
                print(o.tree())
            for x in o.findings:
                print(f"  {x}")
    fail = any(o.errors or (args.strict and o.warnings) for o in results.values())
    return 1 if fail else 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
