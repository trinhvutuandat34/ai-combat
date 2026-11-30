# chain383 = OSH diagnostic (lab/FINALS_PLAN.md 11-29 06:00).
Set-Location "D:\ai-combat-sdk2"
$env:PYTHONPATH = "lab;lab/r2_tools"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$st = "lab/results/osh_status.txt"
"start $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st
& ".\.venv\Scripts\python.exe" -u lab/league.py --cells lab/_chk/osh.txt --out lab/results/osh.jsonl --workers 8 --fast my_agents/_checkpoints/osfinal.yaml my_agents/_sweep/finals/osg/osgg03.yaml my_agents/_sweep/finals/osg/osgg04.yaml *>> "lab/results/osh_run.log"
"league exit $LASTEXITCODE $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st
& ".\.venv\Scripts\python.exe" -u lab/r2_tools/osh.py report *>> "lab/results/osh_report.txt"
"scan done $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st
