"""CLI for qa-flaky-detector."""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

from . import __version__
from .core import analyse_runs, run_suite


def build_parser():
    p = argparse.ArgumentParser(
        prog="qa-flaky-detector", description="Analyse flakiness from run records or a demo suite."
    )
    p.add_argument(
        "records",
        nargs="?",
        default="-",
        type=Path,
        help="JSONL run records {test,outcome,duration} (demo if - absent file)",
    )
    p.add_argument("--demo", action="store_true", help="run the built-in demo suite")
    p.add_argument("--repeats", type=int, default=10)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.demo or str(args.records) == "-":
            rng = random.Random(7)
            state = {"n": 0}

            def flaky():
                state["n"] += 1
                if rng.random() < 0.5:
                    raise AssertionError("intermittent")

            def stable():
                return True

            report = run_suite({"flaky-test": flaky, "stable-test": stable}, repeats=args.repeats)
        else:
            rows = [
                json.loads(line)
                for line in args.records.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
            report = analyse_runs(rows)
        print(
            json.dumps(report, indent=2)
            if args.json
            else f"flaky={report['flaky_tests']} score={report['flake_score']}"
        )
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
