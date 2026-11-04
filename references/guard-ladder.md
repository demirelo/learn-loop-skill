# The guard ladder, with examples

A guard is good when it fails on the mistake without anyone remembering the
lesson. Climb as high as you can in the time you have.

## Rung 1: check (strongest)

A script, test, lint, git hook or CI step that exits non-zero on the mistake
and names it.

How to build one:

1. Write down the mistake as a property that can be tested: "no file states
   a time later than now", "every handoff names a command and an exit code",
   "no command in this repo hard-deletes".
2. Write the smallest check for that property. Prefer the standard library
   and plain shell, so the check runs anywhere.
3. **Negative test:** make a bad case that contains the mistake. Run the
   check and see it fail with the specific message. Then run it on the
   corrected case and see it pass. Put both runs in the ledger's Proof line.
4. Wire it in where the work happens: a pre-commit hook, the CI job, the
   script that starts the task, or the tool that writes the output.

Examples (generic versions are in `examples/`):

| Mistake | Check |
|---------|-------|
| A status message stated a time that had not happened yet | `time-lint.sh FILE` fails on any UTC time later than now |
| A reviewer read an out-of-date copy of a file | `copy-fresh.sh ORIGINAL COPY` fails when the copy is older or shorter |
| Files were hard-deleted when they should go to the Trash | `no-hard-delete.sh DIR` fails on any `rm -rf` in the cleanup scripts |
| A sub-agent said tests passed without running them | a handoff check that fails when the report has no command and exit-code line |
| A negative test only checked "non-zero exit" | a test helper that requires an expected error message argument |
| A timestamp was typed by hand | a helper that writes the time field from the clock and lints it |

## Rung 2: rule

A written rule where the work starts: a brief or prompt template, a PR
template, a checklist, a runbook step. Use a rule when a check is not
possible yet (for example, a judgement call) or would take too long right
now. Say in the ledger which check would replace it later.

Good rules are short, concrete and placed where they are read at the right
moment. "Before you open a PR, run X" in the PR template beats a paragraph
in a wiki nobody opens.

## Rung 3: memory

A note in a memory file or a lessons list. It depends on someone reading it
at the right time. Use it for preferences and context, never as the only
guard for a mistake that gave a wrong result.

## When the guard failed (a repeat)

- rule → check: the rule was not read or not followed; automate it.
- check → stronger check: the check covered the instance, not the class.
  Replace a list of known bad cases with an allow-list of good ones, or move
  the logic into one shared helper that fails closed, and add negative tests
  for cases nobody has hit yet.
- Two repeats in the same class: stop patching. Write a short redesign that
  closes the class by construction, and ask the user before you change
  scope or policy.

## Agent hooks: checks on the agent's own actions

Some mistakes happen in the agent's own commands (a hard delete, a push to
the wrong branch). Guard those where the command starts:

- **Claude Code:** a `PreToolUse` hook on `Bash` in `~/.claude/settings.json`
  (all projects) or `.claude/settings.json` (one project). Exit code 2 blocks
  the command and shows the reason to the agent. Example:
  `examples/agent-hooks/no_hard_delete_hook.py`:

  ```json
  {"hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command",
    "command": "python3 -I /path/to/no_hard_delete_hook.py", "timeout": 5}]}]}}
  ```

- **Other agents (Codex, Cursor, Gemini CLI, ...):** use the hook or rule
  mechanism your agent version provides, if any; the same script works as a
  plain check: `no_hard_delete_hook.py --command "<cmd>"` exits 2 on a hard
  delete. Where the agent has no hook, guard the result instead: a git
  pre-commit hook or a CI step that fails on the mistake.

An agent hook changes the user's tool settings, so ask first. Test it both
ways before you switch it on, and watch for false positives: a hook that
blocks good work is a new mistake to record and fix.
