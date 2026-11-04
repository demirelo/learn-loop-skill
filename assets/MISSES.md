# Mistake ledger

One entry per mistake whose cause can come back. Numbers only go up. Fix an
old entry with an `- Addendum ...` line, never by rewriting it. Format and
rules: `references/ledger-format.md` of the mistake-guard skill. Check this
file with `ledger_lint.py MISSES.md`.

No entries yet. The first one looks like this:

<!--
## 1 Reported a passing test that never ran
- What: the summary said "all 40 tests pass"; the test command had not run in this session.
- Source: claude
- Kind: correctness
- Guard: rule: every reported number names the command that produced it, in the same line.
-->
