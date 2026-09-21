[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'

function Stop-Gate {
    param([Parameter(Mandatory)][string]$Message)

    Write-Error $Message
    exit 1
}

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Stop-Gate 'Git is not available on PATH.'
}

if (-not (Get-Command codex -ErrorAction SilentlyContinue)) {
    Stop-Gate 'Codex CLI is not available. Install @openai/codex and authenticate before committing.'
}

$repoRoot = (& git rev-parse --show-toplevel 2>$null)
if ($LASTEXITCODE -ne 0 -or -not $repoRoot) {
    Stop-Gate 'Unable to locate the Git repository root.'
}
$repoRoot = $repoRoot.Trim()

& git diff --cached --quiet --no-ext-diff
$diffExitCode = $LASTEXITCODE
if ($diffExitCode -eq 0) {
    Write-Host 'Codex commit gate: no staged changes to review.'
    exit 0
}
if ($diffExitCode -ne 1) {
    Stop-Gate "Unable to inspect staged changes (git diff exit code $diffExitCode)."
}

$schemaPath = Join-Path $repoRoot 'scripts/codex-review.schema.json'
if (-not (Test-Path -LiteralPath $schemaPath -PathType Leaf)) {
    Stop-Gate "Review schema is missing: $schemaPath"
}

$resultPath = [System.IO.Path]::GetTempFileName()
$prompt = @'
You are the independent code-review gate for this repository.

Review only the staged Git changes. Inspect them with `git diff --cached --no-ext-diff`
and read repository files as needed for context. Do not modify files.

Focus on correctness, security, authentication and authorization, data-loss risk,
race conditions, concurrency, API contract violations, breaking changes, error
handling, edge cases, performance regressions, resource leaks, and missing tests.

Classify every finding as CRITICAL, HIGH, MEDIUM, or LOW. Set verdict to FAIL if
and only if at least one CRITICAL or HIGH finding exists; otherwise set it to PASS.
Return the final response using the supplied JSON schema. Keep findings specific,
actionable, and tied to staged lines whenever possible.
'@

try {
    Write-Host ''
    Write-Host '======================================'
    Write-Host ' Running independent Codex review'
    Write-Host '======================================'
    Write-Host ''

    $prompt | & codex exec --ephemeral --sandbox read-only --cd $repoRoot `
        --output-schema $schemaPath --output-last-message $resultPath -
    if ($LASTEXITCODE -ne 0) {
        Stop-Gate "Codex review failed to run (exit code $LASTEXITCODE)."
    }

    # Codex writes UTF-8. Windows PowerShell 5.1 would otherwise decode it with the ANSI code page, which turns
    # non-ASCII characters (e.g. Korean text or typographic quotes) into bytes that break the JSON parse.
    $rawResult = Get-Content -LiteralPath $resultPath -Raw -Encoding UTF8
    try {
        $review = $rawResult | ConvertFrom-Json -ErrorAction Stop
    }
    catch {
        Write-Host $rawResult
        Stop-Gate 'Codex returned an invalid structured review result.'
    }

    Write-Host "Summary: $($review.summary)"
    if ($review.findings.Count -eq 0) {
        Write-Host 'Findings: none'
    }
    else {
        Write-Host 'Findings:'
        foreach ($finding in $review.findings) {
            $location = $finding.file
            if ($null -ne $finding.line) {
                $location = "$location`:$($finding.line)"
            }
            Write-Host "- [$($finding.severity)] $($finding.title) ($location)"
            Write-Host "  $($finding.details)"
        }
    }

    $blockingFindings = @($review.findings | Where-Object {
        $_.severity -in @('CRITICAL', 'HIGH')
    })

    if ($review.verdict -ne 'PASS' -or $blockingFindings.Count -gt 0) {
        Write-Host ''
        Write-Host 'CODEX_VERDICT=FAIL'
        Stop-Gate 'Codex found a CRITICAL or HIGH issue. Resolve valid findings, stage the fixes, and retry.'
    }

    Write-Host ''
    Write-Host 'CODEX_VERDICT=PASS'
    Write-Host 'Codex review passed.'
    exit 0
}
finally {
    if (Test-Path -LiteralPath $resultPath) {
        Remove-Item -LiteralPath $resultPath -Force
    }
}
