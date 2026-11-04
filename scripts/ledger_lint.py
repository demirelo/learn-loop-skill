#!/usr/bin/env python3
"""Lint a mistake ledger (MISSES.md). Exit 0 when clean (an empty ledger is clean), 1 on any problem, 2 on bad usage.

Usage: ledger_lint.py MISSES.md

Rules (see references/ledger-format.md):
  1. Every entry has What, Source, Kind and Guard with allowed values.
  2. Entry numbers are unique and increasing.
  3. A check guard has a Proof line.
  4. A correctness mistake never has only a memory guard.
  5. "Repeat of: #N" points to an earlier entry and its guard is stronger;
     a check that repeats a check needs a "Why stronger:" line.
Standard library only, so it runs anywhere Python 3.8+ runs.
"""
import re
import sys

SOURCES = {"agent", "sub-agent", "reviewer", "tool", "process", "user-input"}
# Older ledgers name the agent directly; accept those names as the agent.
AGENT_NAMES = {"claude", "codex", "gpt", "gemini", "cursor", "copilot"}
KINDS = {"correctness", "process", "communication"}
STRENGTH = {"memory": 0, "rule": 1, "check": 2}
HEADING = re.compile(r"^##\s+(\d+)\b(.*)$")
FIELD = re.compile(r"^-\s+([A-Za-z][A-Za-z ]*?):\s*(.*)$")


def parse(text):
    """Return a list of (number, line_no, fields). Text before the first entry is ignored."""
    entries = []
    # Blank out HTML comments but keep their newlines, so line numbers stay right.
    text = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    for line_no, line in enumerate(text.splitlines(), 1):
        h = HEADING.match(line)
        if h:
            entries.append((int(h.group(1)), line_no, {}))
            continue
        if not entries:
            continue
        f = FIELD.match(line)
        if f:
            key = f.group(1).strip().lower()
            if key.startswith("addendum"):
                continue
            # The first occurrence wins; a duplicate field is reported.
            fields = entries[-1][2]
            if key in fields:
                fields.setdefault("_duplicates", []).append(key)
            else:
                fields[key] = f.group(2).strip()
    return entries


def guard_kind(guard):
    m = re.match(r"^(check|rule|memory)\s*:", guard)
    return m.group(1) if m else None


def lint(text):
    problems = []
    entries = parse(text)
    if not entries:
        return []  # a new ledger with no entries yet is valid
    seen = {}
    last = None
    for num, line_no, f in entries:
        where = f"#{num} (line {line_no})"
        if num in seen:
            problems.append(f"{where}: number {num} is used twice")
        if last is not None and num <= last:
            problems.append(f"{where}: number is not greater than the previous entry #{last}")
        last = num
        for key in f.get("_duplicates", []):
            problems.append(f"{where}: field '{key}' appears twice")
        for key in ("what", "source", "kind", "guard"):
            if not f.get(key):
                problems.append(f"{where}: missing '{key.capitalize()}:' line")
        src = f.get("source", "").split()[0].rstrip(".,;") if f.get("source") else ""
        if src.startswith("agent:") or src in AGENT_NAMES:
            src = "agent"
        if src and src not in SOURCES:
            problems.append(f"{where}: Source '{src}' is not one of {sorted(SOURCES)}")
        kind = f.get("kind", "").split()[0].rstrip(".,;") if f.get("kind") else ""
        if kind and kind not in KINDS:
            problems.append(f"{where}: Kind '{kind}' is not one of {sorted(KINDS)}")
        g = guard_kind(f.get("guard", ""))
        if f.get("guard") and g is None:
            problems.append(f"{where}: Guard must start with 'check:', 'rule:' or 'memory:'")
        if g == "check" and not f.get("proof"):
            problems.append(f"{where}: check guard has no 'Proof:' line (show the check failing on the mistake)")
        if g == "memory" and kind == "correctness":
            problems.append(f"{where}: a correctness mistake needs a check or rule guard, not memory only")
        rep = f.get("repeat of")
        if rep:
            m = re.match(r"^#(\d+)\b", rep)
            if not m:
                problems.append(f"{where}: 'Repeat of:' must name an entry as #N")
            else:
                prev = int(m.group(1))
                if prev not in seen:
                    problems.append(f"{where}: repeats #{prev}, which is not an earlier entry")
                elif g is not None:
                    old = seen[prev]
                    if old is not None and STRENGTH[g] < STRENGTH[old]:
                        problems.append(f"{where}: repeat of #{prev} uses a weaker guard ({g} < {old})")
                    elif old is not None and STRENGTH[g] == STRENGTH[old]:
                        if g != "check":
                            problems.append(f"{where}: repeat of #{prev} keeps the same guard kind ({g}); the old guard failed, use a stronger kind")
                        elif not f.get("why stronger"):
                            problems.append(f"{where}: check repeats a check (#{prev}); add 'Why stronger:' saying how it closes the class")
        seen[num] = g
    return problems


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        print(f"LEDGER-LINT: cannot read {argv[1]}: {exc}", file=sys.stderr)
        return 2
    problems = lint(text)
    for p in problems:
        print(f"LEDGER-LINT: {p}")
    if problems:
        return 1
    print(f"LEDGER-LINT ok {argv[1]} ({len(parse(text))} entries)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
