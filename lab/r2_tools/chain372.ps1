# chain372 = OSB daemon (lab/FINALS_PLAN.md 11-28 OSB): wait for PX2 (chain371) to finish, then osb.py run + gate.
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
$env:PYTHONIOENCODING = "utf-8"
$st = "lab/results/osb_status.txt"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
Log "OSB waiting for PX2"
while (-not (Select-String -Path "lab/results/px2_status.txt" -Pattern 'daemon done' -Quiet)) { Start-Sleep 60 }
Log "OSB run start"
& $py lab/r2_tools/osb.py run *>> "lab/results/osb_run.log"
Log "run exit $LASTEXITCODE, winner $(Get-Content lab/results/osb_winner.txt -ErrorAction SilentlyContinue)"
& $py lab/r2_tools/osb.py gate *>> "lab/results/osb_run.log"
Log "gate exit $LASTEXITCODE"
Log "daemon done"
