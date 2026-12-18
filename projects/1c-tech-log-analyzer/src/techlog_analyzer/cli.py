"""Command-line interface for 1C technological log summaries."""

from __future__ import annotations

import argparse
import json
from itertools import chain
import sys

from .parser import iter_events, iter_paths
from .report import analyze


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Summarize TLOCK/TDEADLOCK/TTIMEOUT events from 1C logs")
    parser.add_argument("paths", nargs="+", help="Log files or directories")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--examples", type=int, default=10)
    args = parser.parse_args(argv)
    if args.examples < 0:
        parser.error("--examples must be non-negative")
    try:
        events = chain.from_iterable(iter_events(path) for path in iter_paths(args.paths))
        report = analyze(events, example_limit=args.examples)
    except (OSError, UnicodeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    if args.format == "json":
        print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Entries: {report.total_entries} | Lock-related: {report.interesting_entries}")
        for event, count in report.event_counts.items():
            print(f"  {event:<12} {count}")
        print("Top sessions:")
        for session, count in report.affected_sessions.items():
            print(f"  {session}: {count}")
        print("Example locations:")
        for example in report.examples:
            print(f"  {example['event']} {example['file']}:{example['line']} ({example['time']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
