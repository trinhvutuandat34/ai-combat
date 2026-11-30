# chain362 = SPD probe runner (lab/FINALS_PLAN.md 11-27 10:00 SPD, design): blo_15 (rows reused) + SPD variants on lab/_chk/spd_probe.txt
param([int]$W = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$T = @("my_agents/_checkpoints/blo_15.yaml", "my_agents/_sweep/finals/spd/spd_v260.yaml", "my_agents/_sweep/finals/spd/spd_v260d.yaml",
       "my_agents/_sweep/finals/spd/spd_v280.yaml")
& $py lab/league.py --out lab/results/spd_probe.jsonl --cells lab/_chk/spd_probe.txt --fast --workers $W @T *> lab/results/spd_probe.log
"spd probe exit $LASTEXITCODE $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/spd_status.txt
