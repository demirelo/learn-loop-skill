# How we learn from mistakes

1. **Find:** anyone (you, the agent, a sub-agent, a reviewer, a tool) can find a mistake.
2. **Say it:** one line to the owner at once: "Mistake: … Guard: …".
3. **Fix twice:** fix the instance, then add a guard the same day.
   Prefer a check with a negative test, then a rule where the work starts,
   then a memory note. Memory alone never guards a wrong result.
4. **Record:** add an entry to `MISSES.md` and run `ledger_lint.py MISSES.md`.
5. **Before work:** read `MISSES.md` before a task of a kind that failed
   before, and apply its guards.
6. **Repeats:** a repeat means the guard failed. Replace it with a stronger
   kind. Two repeats in one class: redesign so the class cannot happen.
7. **Weekly:** read the week's entries. Turn rules that keep being needed
   into checks. Note which guards caught something.
