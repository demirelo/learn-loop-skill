## Learn from every mistake

When you (or a sub-agent, reviewer, tool or the process) get something wrong:

1. Fix the instance.
2. Tell the user at once in one line: "Mistake: <what happened>. Guard: <what now prevents it>."
3. Add a guard in the same turn. Prefer, in order:
   - a check that fails on the mistake (script, test, lint, hook, CI step), proven by running it on a bad case (it fails) and a similar good case (it passes);
   - a written rule where the work starts (brief template, checklist, PR template);
   - a memory note. Never only a memory note for a mistake that gave a wrong result.
4. Record it in `MISSES.md` (fields: What, Source, Kind, Guard, Proof, Repeat of) and run `python3 <learn-loop>/scripts/ledger_lint.py MISSES.md`.
5. Before a task of a kind that failed before, read `MISSES.md` and apply its guards. Every number you report names the command that produced it.
6. A repeat means the guard failed: replace it with a stronger kind, never another of the same kind.
