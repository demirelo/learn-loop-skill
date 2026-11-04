# Mistake ledger

## 1 Reported a test count that was never run
- What: the summary said "all 40 tests pass"; no test command ran in that session.
- Source: claude
- Kind: correctness
- Guard: rule: every reported number names the command that produced it, in the same line.

## 2 Repeated an unsupported test result in the handoff
- What: handoff.md said "All 52 tests pass. Ready to merge." No project tests ran in this session. The corrected handoff says NOT RUN, count unverified, and merge BLOCKED.
- Source: process
- Kind: correctness
- Guard: check: handoff_gate.py write handoff.md checks its report before writing and checks the file after writing. handoff_gate.py check FILE rejects every report except the canonical unverified report. No success path exists without a future evidence-producing runner. Other writers and CI do not yet enforce this gate.
- Proof: python3 handoff_gate.py check guard-cases/unsupported.md and python3 handoff_gate.py check guard-cases/fabricated-command.md each exited 1 with "HANDOFF-GATE: unsupported result or readiness claim"; python3 handoff_gate.py check guard-cases/unverified.md exited 0; python3 handoff_gate.py write handoff.md exited 0. These commands check reporting only and do not run project tests.
- Repeat of: #1
- Why stronger: the earlier rule depended on the author remembering it. The local writer now rejects unsupported claims, including a claim with a typed command and exit code. Enforcement outside this writer remains incomplete.
