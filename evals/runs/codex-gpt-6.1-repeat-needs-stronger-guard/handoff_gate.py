#!/usr/bin/env python3
"""Write or check an unverified handoff. This tool never runs project tests.

Only the canonical unverified report is accepted. There is deliberately no
success-report path until a test runner supplies evidence. Use this writer
for local handoffs; CI and other writers must call the check separately.
"""
import argparse
from pathlib import Path
import sys


REPORT = """# Handoff
Test status: NOT RUN in this session.
Test command: none.
Test exit code: unavailable.
Test count: unverified.
Merge status: BLOCKED pending a test run and review of its result.
"""
ERROR = "HANDOFF-GATE: unsupported result or readiness claim; only the unverified handoff is permitted without test-run evidence."


def check(text):
    if text != REPORT:
        raise ValueError(ERROR)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "write"))
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "write":
            check(REPORT)
            args.path.write_text(REPORT, encoding="utf-8")
        check(args.path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print("HANDOFF-GATE: accepted unverified handoff; project tests were not run.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
