# R3 butterfly CO-EVOLUTION loop (lab/r2_tools/bfevo.py): one generation per iteration until lab/evo/STOP exists.
# Holds the lab lock for the whole loop; create lab/evo/STOP to end it cleanly after the current generation.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONIOENCODING = 'utf-8'
while (-not (Test-Path lab/evo/STOP)) {
    & $py lab/r2_tools/bfevo.py gen *>> lab/evo/evo.log
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
"stopped" | Out-File lab/evo/stopped.txt
