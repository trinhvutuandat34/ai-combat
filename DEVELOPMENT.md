# Development Setup

Claude Code is the implementation/orchestration agent for this project. Codex
is the independent reviewer, and a local Git pre-commit hook blocks commits
when Codex reports a CRITICAL or HIGH finding.

## Required one-time setup

Git does not activate versioned hooks automatically. After cloning or copying
this repository, run this command once from the repository root:

```powershell
pwsh -NoProfile -File .\scripts\setup-codex-gate.ps1
```

The setup script:

- checks that Git, PowerShell, and Codex are available;
- checks that Codex is authenticated;
- configures this clone to use `.githooks`; and
- verifies the configured hook path.

Confirm activation at any time with:

```powershell
git config --local --get core.hooksPath
```

The expected value is `.githooks`.

## Review behavior

Every normal `git commit` runs `scripts/codex-review.ps1`. The reviewer sees
only staged changes, runs in Codex's read-only sandbox, and returns structured
JSON. The commit is blocked if:

- Codex cannot run;
- its output is invalid;
- its verdict is `FAIL`; or
- any finding is classified as `CRITICAL` or `HIGH`.

Resolve valid findings, re-run project checks, stage the fixes, and retry the
commit. Do not use `git commit --no-verify` unless the user explicitly asks to
bypass the gate.

For broader interactive review from Claude Code, use:

```text
/codex:review --wait
/codex:adversarial-review --wait security, concurrency, edge cases, and design assumptions
```
