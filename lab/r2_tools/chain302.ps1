# chain302 = OS5 perch-defence second step (lab/FINALS_PLAN.md 11-23 12:30 "OS5"; rules + cells registered before any
# OS5 game): waits for the OS3 dev standings (BASE5 = their leader), builds, runs; 4 workers.
# Log lab/results/os5.log ; marker lab/results/os5.done
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
while (-not (Test-Path lab/results/os3_pd_dev.txt)) { Start-Sleep -Seconds 60 }
& $py lab/r2_tools/os5.py build *> lab/results/os5_build.log
$rc = $LASTEXITCODE
if ($rc -eq 0) { & $py lab/r2_tools/os5.py run *> lab/results/os5_run.log; $rc = $LASTEXITCODE }
"exit $rc" | Out-File -Encoding ascii lab/results/os5.done
