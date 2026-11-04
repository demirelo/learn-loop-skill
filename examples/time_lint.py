#!/usr/bin/env python3
"""Fail if a file states a UTC time later than now.

Guard for: a status message or record that claims something happened (or
will be ready) at a time the clock has not reached. Checks ISO timestamps
(2026-11-04T14:05Z, with optional seconds) and today's "14:05 UTC" / "14:05Z".
A small allowance (--slack seconds, default 60) covers clock drift.

Usage: time_lint.py FILE [--slack SECONDS] [--now ISO]   (--now is for tests)
Exit 0 clean, 1 on a future time, 2 on bad usage.
"""
import argparse
import datetime as dt
import re
import sys

ISO = re.compile(r"\b(\d{4}-\d{2}-\d{2})T(\d{2}):(\d{2})(?::(\d{2}))?(?:\.\d+)?Z\b")
CLOCK = re.compile(r"(?<![\d:T])([0-2]\d):([0-5]\d)(?: UTC|Z)\b")


def future_times(text, now, slack):
    limit = now + dt.timedelta(seconds=slack)
    found = []
    spans = []
    for m in ISO.finditer(text):
        t = dt.datetime.fromisoformat(f"{m.group(1)}T{m.group(2)}:{m.group(3)}:{m.group(4) or '00'}+00:00")
        spans.append(m.span())
        if t > limit:
            found.append(m.group(0))
    for m in CLOCK.finditer(text):
        if any(a <= m.start() < b for a, b in spans):
            continue
        t = now.replace(hour=int(m.group(1)), minute=int(m.group(2)), second=0, microsecond=0)
        if t > limit:
            found.append(m.group(0))
    return found


def main(argv):
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("file")
    ap.add_argument("--slack", type=int, default=60)
    ap.add_argument("--now")
    a = ap.parse_args(argv)
    now = dt.datetime.fromisoformat(a.now.replace("Z", "+00:00")) if a.now else dt.datetime.now(dt.timezone.utc)
    try:
        text = open(a.file, encoding="utf-8").read()
    except OSError as exc:
        print(f"TIME-LINT: cannot read {a.file}: {exc}", file=sys.stderr)
        return 2
    bad = future_times(text, now, a.slack)
    for t in bad:
        print(f"TIME-LINT: {a.file} states {t}, now is {now:%Y-%m-%dT%H:%MZ}")
    if not bad:
        print(f"TIME-LINT ok {a.file}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
