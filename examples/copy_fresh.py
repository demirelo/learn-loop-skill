#!/usr/bin/env python3
"""Fail if a derived copy of a file is out of date.

Guard for: a reviewer, agent or page that reads a copy (a cleaned, redacted
or exported version) that someone made once and never refreshed. The copy
must record the hash of the original it came from on its first line:

    <!-- source-sha256: <hex> -->

Usage: copy_fresh.py ORIGINAL COPY
       copy_fresh.py --stamp ORIGINAL COPY   (write the header after you regenerate the copy)
Exit 0 fresh, 1 stale or unstamped, 2 on bad usage.
"""
import hashlib
import re
import sys

HEADER = re.compile(r"^<!-- source-sha256: ([0-9a-f]{64}) -->$")


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def main(argv):
    stamp = argv[:1] == ["--stamp"]
    args = argv[1:] if stamp else argv
    if len(args) != 2:
        print("usage: copy_fresh.py [--stamp] ORIGINAL COPY", file=sys.stderr)
        return 2
    original, copy = args
    try:
        want = sha(original)
        lines = open(copy, encoding="utf-8").read().splitlines(keepends=True)
    except OSError as exc:
        print(f"COPY-FRESH: cannot read: {exc}", file=sys.stderr)
        return 2
    if stamp:
        body = lines[1:] if lines and HEADER.match(lines[0].rstrip("\n")) else lines
        with open(copy, "w", encoding="utf-8") as fh:
            fh.write(f"<!-- source-sha256: {want} -->\n" + "".join(body))
        print(f"COPY-FRESH stamped {copy}")
        return 0
    m = HEADER.match(lines[0].rstrip("\n")) if lines else None
    if not m:
        print(f"COPY-FRESH: {copy} has no source-sha256 header; regenerate it and run --stamp")
        return 1
    if m.group(1) != want:
        print(f"COPY-FRESH: {copy} was made from an older {original}; regenerate it")
        return 1
    print(f"COPY-FRESH ok {copy}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
