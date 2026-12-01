# chain299 = OS2 turn-in follow-up (lab/FINALS_PLAN.md 11-23 08:29 "OS2"; registered before any OS2 game), 4 workers
# next to chain298 (OS1). Log lab/results/os2.log ; marker lab/results/os2.done
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
& $py lab/r2_tools/os2.py run *> lab/results/os2_run.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/os2.done
