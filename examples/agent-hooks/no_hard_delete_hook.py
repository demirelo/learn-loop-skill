#!/usr/bin/env python3
"""Agent shell hook: block permanent deletes; ask for a move to the Trash instead.

Guard for: an agent hard-deleted files when the rule was "move to the Trash".
Blocks rm, rmdir, unlink, shred, find -delete, and Python/Node delete calls, unless
every target path is inside an allowed prefix. `git rm` is allowed (git keeps
history). Heredoc bodies count as data unless they are fed to a shell or interpreter.

Allowed prefixes: colon-separated absolute paths in LEARN_LOOP_DELETE_OK
(for example a scratch folder); none by default.

Two ways to run it:
  - Claude Code PreToolUse hook on Bash: reads the hook JSON on stdin; exit 2 blocks
    the call and shows the reason to the agent.
  - Any other agent or wrapper:  no_hard_delete_hook.py --command "<shell command>"
    (exit 2 = refuse to run it).
"""
import json
import os
import re
import shlex
import sys

ALLOWED = tuple(p.rstrip("/") + "/" for p in os.environ.get("LEARN_LOOP_DELETE_OK", "").split(":") if p.startswith("/"))
DELETE_CMDS = {"rm", "rmdir", "unlink", "shred", "srm"}
CODE_DELETES = re.compile(r"shutil\.rmtree|os\.(remove|unlink|rmdir|removedirs)\(|\.unlink\(|fs\.(rm|rmSync|unlink|unlinkSync|rmdir|rmdirSync)\(|rimraf")
SEPARATORS = {";", "&&", "||", "|", "&", "(", ")", "{", "}", "\n"}
MSG = "Blocked: hard delete. Move it to the Trash: mv -- <path> ~/.Trash/"


def inside_allowed(path, cwd):
    if not path or any(c in path for c in "$`*?[{"):
        return False  # cannot prove where a variable or glob points
    p = os.path.normpath(os.path.join(cwd, os.path.expanduser(path)))
    real = os.path.realpath(p)
    return any((x + "/").startswith(a) for x in (p, real) for a in ALLOWED)


HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1[^\n]*\n(.*?)\n[ \t]*\2[ \t]*(?=\n|$)", re.S)


def strip_heredocs(command):
    # A heredoc body is data written to a file or stdin, not commands to run
    # (unless it is fed to a shell; that case is kept).
    def repl(m):
        head = command[:m.start()].rsplit("\n", 1)[-1]
        if re.search(r"\b(ba|z|k)?sh\b|\bsource\b|\bpython[0-9.]*\b|\bnode\b|\bperl\b|\bruby\b", head):
            return m.group(0)
        return m.group(0)[: m.group(0).index("\n") + 1] + m.group(2)
    return HEREDOC.sub(repl, command)


def tokens(command):
    command = strip_heredocs(command)
    lex = shlex.shlex(command, posix=True, punctuation_chars=";&|(){}")
    lex.whitespace_split = True
    lex.commenters = ""
    try:
        return list(lex)
    except ValueError:
        return None  # unbalanced quotes: fall back to a plain scan


def problems(command, cwd):
    found = []
    if CODE_DELETES.search(strip_heredocs(command)):
        found.append("a code-level delete call (rmtree/remove/unlink/rm)")
    toks = tokens(command)
    if toks is None:
        if re.search(r"(^|[\s;&|(])(rm|rmdir|unlink|shred)\s", command):
            found.append("a delete command (could not parse the quoting)")
        return found
    for i, t in enumerate(toks):
        base = os.path.basename(t)
        if base == "find" or t == "-delete":
            if t == "-delete":
                found.append("find -delete")
            continue
        if base not in DELETE_CMDS:
            continue
        if i > 0 and toks[i - 1] == "git":
            continue  # git rm: tracked in history
        targets = []
        for nxt in toks[i + 1:]:
            if nxt in SEPARATORS:
                break
            if nxt.startswith("-") and nxt != "-":
                continue
            targets.append(nxt)
        bad = [x for x in targets if not inside_allowed(x, cwd)] or ([] if targets else ["(no target)"])
        if bad:
            found.append(f"{base} {' '.join(bad)}")
    return found


def main(argv):
    if argv[:1] == ["--command"] and len(argv) == 2:
        command, cwd = argv[1], os.getcwd()
    else:
        try:
            data = json.load(sys.stdin)
        except ValueError:
            return 0
        if data.get("tool_name") != "Bash":
            return 0
        command = (data.get("tool_input") or {}).get("command") or ""
        cwd = data.get("cwd") or os.getcwd()
    found = problems(command, cwd)
    if found:
        print(f"{MSG}\nFound: {'; '.join(found)}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
