# chain381 = OSF (lab/FINALS_PLAN.md 11-29 03:58): osf.py run + gate stub.
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
$env:PYTHONIOENCODING = "utf-8"
$st = "lab/results/osf_status.txt"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
Log "OSF run start"
& $py lab/r2_tools/osf.py run *>> "lab/results/osf_run.log"
Log "run exit $LASTEXITCODE, winner $(Get-Content lab/results/osf_winner.txt -ErrorAction SilentlyContinue)"
& $py lab/r2_tools/osf.py gate *>> "lab/results/osf_run.log"
Log "daemon done"
