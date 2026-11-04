#!/usr/bin/env python3
"""Tests for ledger_lint.py. Run: python3 scripts/test_ledger_lint.py"""
import os
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger_lint  # noqa: E402

GOOD = """# Mistake ledger

## 1 Said tests passed without running them
- What: reported "all tests pass" from an old log.
- Source: sub-agent
- Kind: correctness
- Guard: rule: every handoff lists the exact command and exit code.

## 2 Same again
- What: a sub-agent repeated the old-log claim.
- Source: sub-agent
- Kind: correctness
- Guard: check: handoff-check.sh fails a handoff with no command and exit line.
- Proof: a handoff without an exit line fails with "no exit code"; a full one passes.
- Repeat of: #1
- Addendum (later): also covers reviewers.
"""


def entry(num, **fields):
    lines = [f"## {num} title"]
    for k, v in fields.items():
        lines.append(f"- {k.replace('_', ' ').capitalize()}: {v}")
    return "\n".join(lines) + "\n"


BASE = dict(what="x", source="agent", kind="process", guard="rule: y")


class LintTests(unittest.TestCase):
    def assertProblem(self, text, fragment):
        problems = ledger_lint.lint(text)
        self.assertTrue(any(fragment in p for p in problems), f"expected {fragment!r} in {problems}")

    def test_good_ledger_is_clean(self):
        self.assertEqual(ledger_lint.lint(GOOD), [])

    def test_empty_ledger_is_clean(self):
        self.assertEqual(ledger_lint.lint("# Mistake ledger\n\nNo entries yet.\n"), [])

    def test_commented_example_is_ignored(self):
        text = "<!--\n## 1 x\n- What: x\n-->\n## 1 real\n- What: y\n"
        problems = ledger_lint.lint(text)
        self.assertTrue(any("line 5" in p for p in problems), problems)
        self.assertFalse(any("used twice" in p for p in problems), problems)

    def test_bad_heading_still_parsed(self):
        self.assertProblem("## 3 ok\n- What: x\n", "missing 'Source:'")

    def test_missing_field(self):
        f = dict(BASE); del f["source"]
        self.assertProblem(entry(1, **f), "missing 'Source:'")

    def test_bad_source_and_kind(self):
        self.assertProblem(entry(1, **dict(BASE, source="gremlin")), "Source 'gremlin'")
        self.assertProblem(entry(1, **dict(BASE, kind="vibes")), "Kind 'vibes'")

    def test_agent_name_forms_are_accepted(self):
        for src in ("agent:codex", "claude", "codex", "agent"):
            self.assertEqual(ledger_lint.lint(entry(1, **dict(BASE, source=src))), [], src)

    def test_guard_needs_type(self):
        self.assertProblem(entry(1, **dict(BASE, guard="be careful")), "must start with")

    def test_check_needs_proof(self):
        self.assertProblem(entry(1, **dict(BASE, guard="check: a.sh")), "no 'Proof:' line")

    def test_correctness_not_memory_only(self):
        self.assertProblem(entry(1, **dict(BASE, kind="correctness", guard="memory: note")), "not memory only")

    def test_numbers_unique_and_increasing(self):
        self.assertProblem(entry(2, **BASE) + entry(1, **BASE), "not greater than")
        self.assertProblem(entry(1, **BASE) + entry(1, **BASE), "used twice")

    def test_duplicate_field(self):
        self.assertProblem(entry(1, **BASE) + "- What: again\n", "appears twice")

    def test_repeat_must_point_back(self):
        self.assertProblem(entry(1, **dict(BASE, repeat_of="#5")), "not an earlier entry")
        self.assertProblem(entry(1, **dict(BASE, repeat_of="five")), "as #N")

    def test_repeat_needs_stronger_guard(self):
        first = entry(1, **BASE)  # rule
        self.assertProblem(first + entry(2, **dict(BASE, guard="memory: n", repeat_of="#1")), "weaker guard")
        self.assertProblem(first + entry(2, **dict(BASE, repeat_of="#1")), "same guard kind (rule)")

    def test_check_repeating_check_needs_reason(self):
        c = dict(BASE, guard="check: a.sh", proof="bad fails, good passes")
        text = entry(1, **c) + entry(2, **dict(c, repeat_of="#1"))
        self.assertProblem(text, "Why stronger")
        text_ok = entry(1, **c) + entry(2, **dict(c, repeat_of="#1", why_stronger="allow-list"))
        self.assertEqual(ledger_lint.lint(text_ok), [])

    def test_cli_exit_codes(self):
        here = os.path.dirname(os.path.abspath(__file__))
        script = os.path.join(here, "ledger_lint.py")
        tmp = os.path.join(here, "_tmp_ledger.md")
        try:
            with open(tmp, "w") as fh:
                fh.write(GOOD)
            self.assertEqual(subprocess.run([sys.executable, script, tmp], capture_output=True).returncode, 0)
            with open(tmp, "w") as fh:
                fh.write(entry(1, **dict(BASE, guard="check: a.sh")))
            r = subprocess.run([sys.executable, script, tmp], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertIn("no 'Proof:' line", r.stdout)
            self.assertEqual(subprocess.run([sys.executable, script], capture_output=True).returncode, 2)
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)


if __name__ == "__main__":
    unittest.main()
