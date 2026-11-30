# chain304 = PDA1 adversarial stress of os1p19 in perch defence (lab/FINALS_PLAN.md 11-23 15:01 "PDA1"; rules registered
# before any PDA1 game); 4 workers. Log lab/results/pda1.log ; marker lab/results/pda1.done
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
& $py lab/r2_tools/pda1.py run *> lab/results/pda1_run.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/pda1.done
