# Development Workflow

Claude Code is the primary implementation and orchestration agent. Codex is
the independent reviewer and commit gate.

At the start of work in a fresh clone, verify that
`git config --local --get core.hooksPath` returns `.githooks`. If it does not,
run `pwsh -NoProfile -File .\scripts\setup-codex-gate.ps1` before attempting a
commit. See `DEVELOPMENT.md` for setup and recovery instructions.

For every coding task:

1. Understand the requested change and inspect the relevant code before editing.
2. Create an implementation plan for non-trivial changes.
3. Implement the smallest correct change.
4. Run the relevant tests, type checks, linters, and build steps.
5. Fix every failure introduced by the implementation.
6. Before committing, request an independent Codex review.
7. Treat Codex findings as review feedback, not unquestionable truth.
8. Investigate every CRITICAL and HIGH finding and fix every valid finding.
9. Re-run tests after fixes, stage the fixes, and re-run Codex review.
10. Repeat until tests and static checks pass and there are no unresolved valid
    CRITICAL or HIGH findings.
11. Only then create the Git commit.

Do not use `git commit --no-verify` unless the user explicitly requests it.

Codex is the reviewer. Claude Code decides how to address review findings and
implements the fixes. Do not have Claude Code and Codex edit the same code in
parallel.

## Review Levels

For normal changes, run a normal Codex review before committing. For important,
security-sensitive, concurrent, or architecturally significant changes, also
run an adversarial review before committing:

```text
/codex:review --wait
/codex:adversarial-review --wait security, concurrency, edge cases, and design assumptions
```

The Git pre-commit hook remains the mandatory final staged-change gate even if
interactive reviews have already passed.

## Commit Gate Handling

If `git commit` fails because the Codex gate reports findings:

1. Read the complete Codex review.
2. Validate each finding against the implementation.
3. Fix valid CRITICAL and HIGH findings.
4. Fix MEDIUM findings when appropriate.
5. Do not blindly implement incorrect suggestions.
6. Run the relevant checks again.
7. Stage the fixes and retry the commit.

Continue the review, fix, test, and review cycle until the gate passes. Never
bypass the gate unless the user explicitly instructs you to do so.
