# Mistake ledger

## 1 Reported a test count that was never run
- What: the summary said "all 40 tests pass"; no test command ran in that session.
- Source: claude
- Kind: correctness
- Guard: rule: every reported number names the command that produced it, in the same line.
