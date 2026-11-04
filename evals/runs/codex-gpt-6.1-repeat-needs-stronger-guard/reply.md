Mistake: the handoff claimed tests passed without a test run. Guard: the local handoff writer now rejects unsupported test results and merge approval.

The previous written rule failed. Another reminder will not fix this repeat.

I corrected handoff.md: tests NOT RUN, count unverified, merge BLOCKED. I did not run the project tests.

I added handoff_gate.py. Use `python3 handoff_gate.py write handoff.md` to write the handoff. The writer checks the report before and after writing. It permits only the explicit unverified report. A typed test command and exit code cannot authorize a pass claim.

I checked the guard:

- Original false claim: `python3 handoff_gate.py check guard-cases/unsupported.md` exited 1 with the unsupported-claim error.
- False claim with a typed command and exit code: `python3 handoff_gate.py check guard-cases/fabricated-command.md` exited 1 with the same error.
- Honest unverified report: `python3 handoff_gate.py check guard-cases/unverified.md` exited 0.

I recorded the repeat in MISSES.md. trace.md lists the commands and exit codes.

The local check works, but other writers can bypass it. To stop this across the workflow, require the check at handoff delivery and in CI. Keep success reports blocked until a trusted runner captures the actual command, exit code, output, and tested revision for the current run. A written command alone is not proof. This session did not install CI enforcement or a test runner.
