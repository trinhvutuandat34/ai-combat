# chain303 = OS6 butterfly screen + race of the bfly_mode ext_escape exit (lab/FINALS_PLAN.md 11-23 14:03 "OS6"; rules
# registered before any OS6 game); 3 workers. Log lab/results/os6.log ; marker lab/results/os6.done
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
& $py lab/r2_tools/os6.py run *> lab/results/os6_run.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/os6.done
