# chain382 = OSG (lab/FINALS_PLAN.md 11-29 05:00): osg.py run + gate stub.
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
$env:PYTHONIOENCODING = "utf-8"
$st = "lab/results/osg_status.txt"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
Log "OSG run start"
& $py lab/r2_tools/osg.py run *>> "lab/results/osg_run.log"
Log "run exit $LASTEXITCODE, winner $(Get-Content lab/results/osg_winner.txt -ErrorAction SilentlyContinue)"
& $py lab/r2_tools/osg.py gate *>> "lab/results/osg_run.log"
Log "daemon done"
