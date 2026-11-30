# chain384 = OSI (lab/FINALS_PLAN.md 11-29 06:30): osi.py run + gate stub.
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
$env:PYTHONIOENCODING = "utf-8"
$st = "lab/results/osi_status.txt"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
Log "OSI run start"
& $py lab/r2_tools/osi.py run *>> "lab/results/osi_run.log"
Log "run exit $LASTEXITCODE, winner $(Get-Content lab/results/osi_winner.txt -ErrorAction SilentlyContinue)"
& $py lab/r2_tools/osi.py gate *>> "lab/results/osi_run.log"
Log "daemon done"
