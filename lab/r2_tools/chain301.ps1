# chain301 = OS4 b2b relevance screen (lab/FINALS_PLAN.md 11-23 11:22 "OS4"), 2 workers. Log lab/results/os4.log
Set-Location "D:\ai-combat-sdk2"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
& "D:\ai-combat-sdk2\.venv\Scripts\python.exe" lab/r2_tools/os4.py screen *> lab/results/os4_run.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/os4.done
