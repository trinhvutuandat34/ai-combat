# chain374 = OSN daemon (lab/FINALS_PLAN.md 11-28 OSN): wait for OSB2 (chain375) to finish, then osn.py run + gate.
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
$env:PYTHONIOENCODING = "utf-8"
$st = "lab/results/osn_status.txt"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
Log "OSN waiting for OSB2"
while (-not (Select-String -Path "lab/results/osb2_status.txt" -Pattern 'daemon done' -Quiet)) { Start-Sleep 60 }
Log "OSN run start"
& $py lab/r2_tools/osn.py run *>> "lab/results/osn_run.log"
Log "run exit $LASTEXITCODE, winner $(Get-Content lab/results/osn_winner.txt -ErrorAction SilentlyContinue)"
& $py lab/r2_tools/osn.py gate *>> "lab/results/osn_run.log"
Log "gate exit $LASTEXITCODE"
Log "daemon done"
