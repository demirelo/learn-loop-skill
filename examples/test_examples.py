#!/usr/bin/env python3
"""Negative and positive tests for the example guards. Run: python3 examples/test_examples.py"""
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))


def run(script, *args):
    r = subprocess.run([sys.executable, os.path.join(HERE, script), *args], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def write(self, name, text):
        path = os.path.join(self.tmp.name, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path


class TimeLint(Base):
    NOW = "2026-11-04T13:58:00Z"

    def test_future_clock_time_fails(self):
        f = self.write("status.md", "Ready at 14:05 UTC.")
        code, out = run("time_lint.py", f, "--now", self.NOW)
        self.assertEqual(code, 1)
        self.assertIn("states 14:05 UTC", out)

    def test_future_iso_fails(self):
        f = self.write("card.json", '{"askedAt": "2026-11-04T13:59:30Z"}')
        code, out = run("time_lint.py", f, "--now", self.NOW, "--slack", "0")
        self.assertEqual(code, 1)
        self.assertIn("2026-11-04T13:59:30Z", out)

    def test_future_day_fails(self):
        f = self.write("log.md", "done 2026-11-05T01:00Z")
        self.assertEqual(run("time_lint.py", f, "--now", self.NOW)[0], 1)

    def test_past_and_slack_pass(self):
        f = self.write("ok.md", "Started 13:40 UTC, checked 2026-11-04T13:58:30Z.")
        code, out = run("time_lint.py", f, "--now", self.NOW)
        self.assertEqual(code, 0, out)


class CopyFresh(Base):
    def test_unstamped_fails(self):
        o = self.write("orig.md", "a\n")
        c = self.write("copy.md", "a\n")
        code, out = run("copy_fresh.py", o, c)
        self.assertEqual(code, 1)
        self.assertIn("no source-sha256 header", out)

    def test_stale_fails_and_restamp_passes(self):
        o = self.write("orig.md", "lesson 1\n")
        c = self.write("copy.md", "lesson 1\n")
        self.assertEqual(run("copy_fresh.py", "--stamp", o, c)[0], 0)
        self.assertEqual(run("copy_fresh.py", o, c)[0], 0)
        with open(o, "a") as fh:
            fh.write("lesson 2\n")
        code, out = run("copy_fresh.py", o, c)
        self.assertEqual(code, 1)
        self.assertIn("older", out)
        self.assertEqual(run("copy_fresh.py", "--stamp", o, c)[0], 0)
        self.assertEqual(run("copy_fresh.py", o, c)[0], 0)


class NoHardDelete(Base):
    def test_rm_rf_fails(self):
        self.write("clean.sh", "#!/bin/sh\nrm -rf build/\n")
        code, out = run("no_hard_delete.py", self.tmp.name)
        self.assertEqual(code, 1)
        self.assertIn("clean.sh:2", out)

    def test_python_rmtree_fails(self):
        self.write("clean.py", "import shutil\nshutil.rmtree('out')\n")
        code, out = run("no_hard_delete.py", self.tmp.name)
        self.assertEqual(code, 1)
        self.assertIn("clean.py:2", out)

    def test_move_to_trash_and_opt_out_pass(self):
        self.write("clean.sh", '#!/bin/sh\nmv -- build "$HOME/.Trash/"\n# rm -rf is not used here\n'
                               'rm -f /tmp/lockfile  # hard-delete-ok: temp lock, not user data\n')
        code, out = run("no_hard_delete.py", self.tmp.name)
        self.assertEqual(code, 0, out)

    def test_missing_path_is_usage_error(self):
        self.assertEqual(run("no_hard_delete.py", os.path.join(self.tmp.name, "nope"))[0], 2)


if __name__ == "__main__":
    unittest.main()
