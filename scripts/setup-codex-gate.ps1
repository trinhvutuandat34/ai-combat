[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'

function Require-Command {
    param([Parameter(Mandatory)][string]$Name)

    if (-not (Get-Command $Name -ErrorAction SilentlyContinue)) {
        throw "Required command is not available on PATH: $Name"
    }
}

Require-Command git
Require-Command codex

$repoRoot = (& git rev-parse --show-toplevel 2>$null)
if ($LASTEXITCODE -ne 0 -or -not $repoRoot) {
    throw 'Run this script from inside the Git repository.'
}
$repoRoot = $repoRoot.Trim()

$hookPath = Join-Path $repoRoot '.githooks/pre-commit'
$reviewScript = Join-Path $repoRoot 'scripts/codex-review.ps1'
$schemaPath = Join-Path $repoRoot 'scripts/codex-review.schema.json'

foreach ($requiredFile in @($hookPath, $reviewScript, $schemaPath)) {
    if (-not (Test-Path -LiteralPath $requiredFile -PathType Leaf)) {
        throw "Required commit-gate file is missing: $requiredFile"
    }
}

& codex login status
if ($LASTEXITCODE -ne 0) {
    throw 'Codex is not authenticated. Run `codex login`, then rerun this setup.'
}

& git -C $repoRoot config --local core.hooksPath .githooks
if ($LASTEXITCODE -ne 0) {
    throw 'Unable to configure the repository hook path.'
}

$configuredPath = (& git -C $repoRoot config --local --get core.hooksPath).Trim()
if ($configuredPath -ne '.githooks') {
    throw "Unexpected core.hooksPath value: $configuredPath"
}

Write-Host 'Codex commit gate configured successfully.'
Write-Host "Repository: $repoRoot"
Write-Host 'core.hooksPath: .githooks'
