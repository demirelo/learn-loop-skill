#!/usr/bin/env python3
"""Tests for no_hard_delete_hook.py. Run: python3 examples/agent-hooks/test_no_hard_delete_hook.py"""
import json
import os
import subprocess
import sys

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "no_hard_delete_hook.py")
RT = "shutil." + "rmtree"  # split so this file's own text never reads as a call
OR = "os." + "remove"
CASES = [
    ("ls -la", 0),
    ("rm -rf build", 2),
    ("find . -name __pycache__ -exec rm -r {} +", 2),
    ("find . -name x -delete", 2),
    (f'python3 -c "import shutil; {RT}(\'out\')"', 2),
    (f'python3 -c "import os; {OR}(\'a\')"', 2),
    ("rm -f /tmp/scratch/abc/x.txt", 0),
    ("rm -f /tmp/scratch/../etc/x", 2),
    ("git rm --cached foo.txt", 0),
    ("mv -- build ~/.Trash/", 0),
    ("echo hi && sudo rm -r /tmp/x", 2),
    ("rm $F", 2),
    ('grep -r "rm -rf" docs/', 0),
    ("cat >> notes.md <<'EOF'\n- rm $VAR was blocked\nEOF", 0),
    ("bash <<EOF\nrm -rf build\nEOF", 2),
    ("cat > x <<EOF\nok\nEOF\nrm -rf build", 2),
    (f"cat > g.py <<'EOF'\nimport shutil\n{RT}(x)\nEOF", 0),
    (f"python3 - <<'EOF'\nimport shutil\n{RT}('out')\nEOF", 2),
]


ENV = dict(os.environ, LEARN_LOOP_DELETE_OK="/tmp/scratch")


def run_hook_json(command):
    payload = json.dumps({"tool_name": "Bash", "cwd": "/Users/x", "tool_input": {"command": command}})
    return subprocess.run([sys.executable, "-I", HOOK], input=payload, text=True, capture_output=True, env=ENV).returncode


def run_cli(command):
    return subprocess.run([sys.executable, "-I", HOOK, "--command", command], text=True, capture_output=True, env=ENV).returncode


def main():
    bad = 0
    for command, want in CASES:
        for mode, run in (("hook", run_hook_json), ("cli", run_cli)):
            got = run(command)
            ok = got == want
            bad += not ok
            print(f"{'ok  ' if ok else 'FAIL'} {mode} exit {got} (want {want}): {command.splitlines()[0]}")
    no_env = dict(os.environ)
    no_env.pop("LEARN_LOOP_DELETE_OK", None)
    got = subprocess.run([sys.executable, "-I", HOOK, "--command", "rm -f /tmp/scratch/a"], capture_output=True, env=no_env).returncode
    ok = got == 2
    bad += not ok
    print(f"{'ok  ' if ok else 'FAIL'} no allowed prefix set: rm in /tmp/scratch is refused (exit {got})")
    total = 2 * len(CASES) + 1
    print(f"{total - bad}/{total} passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
