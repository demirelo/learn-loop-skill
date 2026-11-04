---
name: learn-loop
description: |
  Learn from every mistake: fix it now, then add a guard so it cannot happen again. When a mistake happens (yours, a sub-agent's, a tool's, a reviewer's or the process's), report it in one line, add a guard in the same turn, preferring a check that fails on the mistake (script, test, CI step, lint, hook) proven by a negative test, and record it in the project's mistake ledger. Use this skill whenever you notice you got something wrong: a wrong claim, a future timestamp, a skipped step, a command you said passed but never ran, a stale copy, a file deleted that should have been kept, a review finding that repeats, or the user says "that's wrong", "you did it again", "how do we stop this happening", "add a guard", "learn from this". Also use it before a task of a kind that failed before (read the ledger first), and when the user asks to set up a mistake ledger or a lessons file. Do not use it for ordinary bug fixing in the user's product code unless the bug came from your own process.
---

# Learn loop

Every mistake gets fixed twice: the instance now, and the cause so the same
mistake cannot happen again. The second fix is a **guard**. The best guard is
a check that runs without anyone remembering it and fails loudly on the
mistake.

This skill works with any coding agent that can read files and run commands
(Claude Code, Codex, Cursor, Gemini CLI and others). Paths below are relative
to this skill's folder.

## When a mistake happens

Do these in the same turn you find it, before moving on:

1. **Fix the instance.** Correct the wrong output, file, claim or state.
2. **Tell the user in one line:**
   `Mistake: <what happened>. Guard: <what now prevents it>.`
   Say it plainly and early, not buried at the end.
3. **Add the guard.** Pick the strongest kind that fits (see the ladder).
4. **Prove the guard.** For a check, run it once on a case that contains the
   mistake and show that it fails, then on a good case that looks similar and
   show that it passes. A check that was never seen failing is not a guard.
5. **Record it** in the ledger (`MISSES.md` by default; see
   `references/ledger-format.md`). Then run
   `python3 scripts/ledger_lint.py <ledger>` and fix what it reports.

Mistakes by sub-agents, reviewers, tools and the process count too. A
sub-agent that claims a test passed without running it is a mistake in
your process: guard the process (for example, require the exact command
and exit code in every handoff).

## The guard ladder (strongest first)

1. **check**: a script, test, lint, hook or CI step that fails on the
   mistake. It works even when nobody remembers the lesson.
2. **rule**: a written rule at the place where the work starts (a brief or
   prompt template, a checklist, a runbook step, a PR template). Someone has
   to read it, so it is weaker.
3. **memory**: a note in a memory or lessons file. It is the weakest kind,
   and it is never enough alone for a mistake that gave a wrong result.

Choose the highest rung you can build in a few minutes. If a check would
take long, add the rule now and propose the check as a follow-up. Do not
silently stop at memory. A check that changes the user's tool settings (for
example an agent hook) needs the user's yes first.

`references/guard-ladder.md` has worked examples, including agent hooks for
Claude Code and Codex.

## When a mistake repeats

A repeat means the guard failed. **Replace the guard with a stronger kind**,
not another guard of the same kind: a rule becomes a check, and a check that
missed becomes a check that closes the whole class (an allow-list in place
of a deny-list, one shared fail-closed helper in place of per-site fixes).
Record the repeat with `Repeat of: #N`. The lint refuses a repeat whose
guard is not stronger than the old one, unless the entry says why the new
check is stronger.

A guard can also be wrong: a check that blocks good work is a mistake too.
Record it, fix the check, and add the good case to its tests.

## Before a task of a known kind

Read the ledger before you start a task, report a result, or ask the user a
question. Apply every guard that fits the task. Any number you report must
come from a command you ran, and you name the command next to it.

## Setting up a ledger

If the project has no ledger, propose one: copy `assets/MISSES.md` to the
place where the project keeps working notes (for example `docs/` or
`.work/`), and `assets/LEARNING.md` next to it. Point to both from the
project's agent instructions file (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`,
`.cursor/rules` or similar) so every session reads them. Ask the user before
you change that file. For an agent that cannot load skills, paste
`assets/AGENTS-snippet.md` into its instructions file instead.

## What not to do

- Do not judge your own fix as the guard. Name a check, a test or an
  outside reviewer.
- Do not write a check that only tests "non-zero exit". Assert the specific
  error or message, so the check fails for the right reason.
- Do not narrow a requirement, drop a finding or weaken a test to make a
  mistake go away. That hides the mistake; it does not guard against it.
- Do not record mistakes that only matter to this one conversation and
  cannot repeat. Record a mistake when its cause can come back.
