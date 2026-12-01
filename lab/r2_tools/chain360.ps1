# chain360 = PLN probe runner (lab/FINALS_PLAN.md 11-26 PLN, registered rule): blo_15 + PLN variants on lab/_chk/pln_probe.txt
param([int]$W = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$T = @("my_agents/_checkpoints/blo_15.yaml", "my_agents/_sweep/finals/pln/pln_ld3.yaml", "my_agents/_sweep/finals/pln/pln_ld6.yaml",
       "my_agents/_sweep/finals/pln/pln_ld10.yaml", "my_agents/_sweep/finals/pln/pln_ld6oc.yaml")
& $py lab/league.py --out lab/results/pln_probe.jsonl --cells lab/_chk/pln_probe.txt --fast --workers $W @T *> lab/results/pln_probe.log
"pln probe exit $LASTEXITCODE $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/pln_status.txt
