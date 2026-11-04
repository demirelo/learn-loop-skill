# Ledger format

The ledger is one Markdown file, `MISSES.md` by default. Each mistake is one
entry. Entries are numbered in order and never renumbered. Fix a wrong entry
with an addendum line, not by rewriting history.

```markdown
## 12 Future time on the status page
- What: the status page said "ready at 14:05 UTC" while the clock said 13:58.
- Source: agent
- Kind: correctness
- Guard: check: scripts/time-lint.sh fails any file that states a UTC time later than now.
- Proof: a file with "23:59 UTC" fails with exit 1 and names the time; the corrected page passes.
- Repeat of: #7
- Why stronger: #7 had a rule ("read the clock first"); this is a check.
```

## Fields

| Field | Required | Values |
|-------|----------|--------|
| `## N title` | yes | N is a unique, increasing integer |
| What | yes | what happened, with the concrete instance |
| Source | yes | `agent` (or `agent:<name>`, e.g. `agent:codex`), `sub-agent`, `reviewer`, `tool`, `process`, `user-input` |
| Kind | yes | `correctness` (wrong result, lost data, false claim), `process` (skipped step, wrong order), `communication` (unclear or misleading message) |
| Guard | yes | starts with `check:`, `rule:` or `memory:`, then where the guard lives |
| Proof | for `check` | the negative test: the bad case that fails, and the good case that passes |
| Repeat of | for repeats | `#N` of the earlier entry |
| Why stronger | when a check repeats a check | how the new check closes the class |

## Rules the lint enforces

`scripts/ledger_lint.py MISSES.md` exits 1 and prints one line per problem:

1. Every entry has What, Source, Kind and Guard, with allowed values.
2. Entry numbers are unique and increasing.
3. A `check:` guard has a Proof line.
4. A `correctness` mistake never has only a `memory:` guard.
5. `Repeat of: #N` points to an earlier entry, and its guard is stronger
   than that entry's guard (check > rule > memory). A check that repeats a
   check needs a `Why stronger:` line.

Addendum lines (`- Addendum ...`) are allowed in any entry; the lint ignores them.
