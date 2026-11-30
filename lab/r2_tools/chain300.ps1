# chain300 = OS3 perch-defence extend-exit follow-up (lab/FINALS_PLAN.md 11-23 09:50 "OS3"; registered before any OS3
# game), 4 workers next to chain298 (OS1) and chain299 (OS2); ends with the final pick + gate.
# Log lab/results/os3.log ; marker lab/results/os3.done
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
& $py lab/r2_tools/os3.py run *> lab/results/os3_run.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/os3.done
