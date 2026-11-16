# Wait for chain146's complete stage-2 campaign, then advance exactly one winner.
$ErrorActionPreference = "Stop"
Set-Location "D:\ai-combat-sdk2"
$queueLock = New-Object System.Threading.Mutex($false, "aicombat_b2b_advance")
try { $queueAcquired = $queueLock.WaitOne(0) } catch [System.Threading.AbandonedMutexException] { $queueAcquired = $true }
if (-not $queueAcquired) { $queueLock.Dispose(); exit 0 }
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try {
    @{ status = "waiting_for_stage2"; pid = $PID } | ConvertTo-Json | Set-Content lab/results/b2b_queue.json -Encoding UTF8
    try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
    @{ status = "advancing"; pid = $PID } | ConvertTo-Json | Set-Content lab/results/b2b_queue.json -Encoding UTF8
    $env:PYTHONUTF8 = "1"
    $env:PYTHONIOENCODING = "utf-8"
    Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
    & .\.venv\Scripts\python.exe lab/r2_tools/b2b_advance.py *> lab/results/b2b_advance.log
    $campaignExit = $LASTEXITCODE
} finally {
    $labLock.ReleaseMutex()
    $labLock.Dispose()
    $queueLock.ReleaseMutex()
    $queueLock.Dispose()
}
exit $campaignExit
