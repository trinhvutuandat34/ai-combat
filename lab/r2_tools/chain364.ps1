# chain364 = SPD side test: blo_15 + spd_v260 vs the bz1 boom-and-zoom family (lab/_chk/spd_bz1.txt; info, does not gate)
param([int]$W = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$T = @("my_agents/_checkpoints/blo_15.yaml", "my_agents/_sweep/finals/spd/spd_v260.yaml")
& $py lab/league.py --out lab/results/spd_bz1.jsonl --cells lab/_chk/spd_bz1.txt --fast --workers $W @T *> lab/results/spd_bz1.log
"spd bz1 exit $LASTEXITCODE $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/spd_bz1_status.txt
