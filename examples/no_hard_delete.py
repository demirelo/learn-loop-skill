#!/usr/bin/env python3
"""Fail if cleanup scripts hard-delete files.

Guard for: a cleanup that removed files permanently when the rule was "move
to the Trash; the owner empties it". Scans shell and Python files for
permanent-delete calls. A line can opt out with the comment
`hard-delete-ok: <reason>`, which a reviewer then sees in the diff.

Usage: no_hard_delete.py PATH...   (files or directories)
Exit 0 clean, 1 on a hard delete, 2 on bad usage.
"""
import os
import re
import sys

PATTERNS = [
    re.compile(r"(^|[\s;&|(`])rm\s+(-[a-zA-Z]*\s+)*"),  # rm, rm -rf, rm -f ...
    re.compile(r"\bshutil\.rmtree\("),
    re.compile(r"\bos\.(remove|unlink|rmdir)\("),
    re.compile(r"\bfind\b.*\s-delete\b"),
    re.compile(r"\bPath\([^)]*\)\.unlink\(|\.unlink\(\)"),
]
SUFFIXES = (".sh", ".bash", ".zsh", ".py")


def files(paths):
    for p in paths:
        if os.path.isdir(p):
            for root, dirs, names in os.walk(p, onerror=lambda e: (_ for _ in ()).throw(e)):
                dirs[:] = [d for d in dirs if d not in (".git", "node_modules")]
                for n in names:
                    if n.endswith(SUFFIXES):
                        yield os.path.join(root, n)
        elif os.path.isfile(p):
            yield p
        else:
            raise FileNotFoundError(p)


def main(argv):
    if not argv:
        print("usage: no_hard_delete.py PATH...", file=sys.stderr)
        return 2
    bad = 0
    try:
        for f in files(argv):
            for i, line in enumerate(open(f, encoding="utf-8", errors="replace"), 1):
                if "hard-delete-ok:" in line:
                    continue
                code = line.split("#", 1)[0]  # ignore comments
                if any(p.search(code) for p in PATTERNS):
                    print(f"NO-HARD-DELETE: {f}:{i}: {line.strip()}")
                    bad = 1
    except OSError as exc:
        print(f"NO-HARD-DELETE: cannot read: {exc}", file=sys.stderr)
        return 2
    if not bad:
        print("NO-HARD-DELETE ok")
    return bad


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
