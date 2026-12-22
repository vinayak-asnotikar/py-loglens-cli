from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .analyzer import analyze_lines, render_markdown


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="loglens",
        description="Summarize Nginx/Apache and JSON-lines web access logs.",
    )
    parser.add_argument("logfile", help="Path to log file (or '-' for stdin)")
    parser.add_argument("--top", type=int, default=5, help="Number of top endpoints to display")
    parser.add_argument(
        "--format",
        choices=["markdown", "json"],
        default="markdown",
        help="Output format",
    )
    args = parser.parse_args(argv)

    if args.logfile == "-":
        lines = sys.stdin
        summary = analyze_lines(lines, top_n=args.top)
    else:
        path = Path(args.logfile)
        if not path.exists():
            print(f"Error: file not found: {path}", file=sys.stderr)
            return 2
        with path.open("r", encoding="utf-8", errors="replace") as fh:
            summary = analyze_lines(fh, top_n=args.top)

    if args.format == "json":
        print(json.dumps(summary, indent=2))
    else:
        print(render_markdown(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
