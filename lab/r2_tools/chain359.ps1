# chain359 = DGF probe runner (lab/FINALS_PLAN.md 11-27 DGF): blo_15 + DGF variants on lab/_chk/dgf_probe.txt (design data)
param([int]$W = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$T = @("my_agents/_checkpoints/blo_15.yaml", "my_agents/_sweep/finals/dgf/dgf_r30.yaml",
       "my_agents/_sweep/finals/dgf/dgf_r40.yaml", "my_agents/_sweep/finals/dgf/dgf_ho40.yaml")
& $py lab/league.py --out lab/results/dgf_probe.jsonl --cells lab/_chk/dgf_probe.txt --fast --workers $W @T *> lab/results/dgf_probe.log
"dgf probe exit $LASTEXITCODE $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/dgf_status.txt
