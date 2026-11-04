# mistake-guard

A Claude Code skill that makes Claude **fix every mistake twice**: once now,
and once so the same mistake cannot happen again.

When Claude (or a sub-agent, a reviewer, a tool, or the process) gets
something wrong, the skill makes Claude:

1. fix the instance;
2. tell you in one line: `Mistake: <what happened>. Guard: <what now prevents it>.`;
3. add a **guard** in the same turn, the strongest kind it can build:
   - **check**: a script, test, lint, hook or CI step that fails on the mistake;
   - **rule**: a written rule where the work starts (brief, PR template, checklist);
   - **memory**: a note, the weakest kind, never enough alone for a wrong result;
4. prove a check by running it on a bad case (it must fail) and a good case (it must pass);
5. record the mistake in a ledger (`MISSES.md`) and lint the ledger.

A repeat means the guard failed, so the next guard must be **stronger**: a
rule becomes a check, and a check that missed becomes one that closes the
whole class. The lint refuses a repeat with a guard that is not stronger.

## Why

Telling a model "be more careful" does not stick. A check does: it runs
every time and does not depend on anyone remembering the lesson. This skill
came from a long-running project where each mistake turned into a small
script: a time lint after Claude stated times that had not happened yet, a
freshness check after a reviewer read a stale copy, a move-to-Trash rule after a
cleanup hard-deleted files. Over a few weeks the ledger grew to more than 90
entries, and most of them became checks.

## What is in the box

| Path | What |
|------|------|
| `SKILL.md` | the instructions Claude follows |
| `references/guard-ladder.md` | how to turn a mistake into a check, with examples |
| `references/ledger-format.md` | the ledger entry format and the lint rules |
| `assets/MISSES.md`, `assets/LEARNING.md` | templates for a new project |
| `scripts/ledger_lint.py` | lints the ledger (exit 1 on any problem) |
| `examples/` | three ready guards with tests: `time_lint.py`, `copy_fresh.py`, `no_hard_delete.py` |
| `evals/` | test cases in the `claude plugin eval` layout |

Everything is Python 3.8+ standard library or plain shell. No dependencies.

## Install

Copy this folder to `~/.claude/skills/mistake-guard/` (all projects) or to a
project's `.claude/skills/mistake-guard/`. Then ask Claude: "set up a mistake
ledger for this repo". Claude copies the templates and asks before it adds a
pointer to your `CLAUDE.md`.

## A ledger entry

```markdown
## 12 Future time on the status page
- What: the status page said "ready at 14:05 UTC" while the clock said 13:58.
- Source: claude
- Kind: correctness
- Guard: check: scripts/time-lint.sh fails any file that states a UTC time later than now.
- Proof: a file with "23:59 UTC" fails with exit 1 and names the time; the corrected page passes.
- Repeat of: #7
- Why stronger: #7 had a rule ("read the clock first"); this is a check.
```

Lint it:

```bash
python3 scripts/ledger_lint.py MISSES.md
```

## Tests

```bash
python3 scripts/test_ledger_lint.py
python3 examples/test_examples.py
```

## FAQ

**Is this a replacement for code review or tests?**
No. It covers the mistakes in how the work is done: false claims, skipped
steps, stale inputs, unsafe cleanups. Your normal tests and reviews stay.

**Does every mistake need a script?**
No. The skill asks for the strongest guard that fits. A judgement call may
only get a rule. But a mistake that gave a wrong result never ends with only
a memory note, and a repeat always climbs a rung.

**Where does the ledger live?**
Wherever the project keeps working notes. The default is `MISSES.md` next to
a short `LEARNING.md` routine, both referenced from `CLAUDE.md`.

## License

MIT
