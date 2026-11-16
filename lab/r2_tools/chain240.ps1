# R4 cycle 56 screen (lab/R4_PLAN.md 11-16 19:20): c55_p300 / c55_p500 (post-pull aim-above offset) on
# lab/_chk/c52_x_cells.txt (72 keys, non-fast; base rows c52_sk35 in lab/results/c52_x.jsonl).
# Log lab/results/r4c56.log ; marker lab/results/r4c56s.done
param([int]$Workers = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
"screen start $(Get-Date) workers $Workers" | Add-Content lab/results/r4c56.log
& $py lab/league.py --scenario back_to_back --workers $Workers --out lab/results/c52_x.jsonl --cells lab/_chk/c52_x_cells.txt my_agents/_sweep/r4/c55_p300.yaml my_agents/_sweep/r4/c55_p500.yaml *> lab/results/r4c56_s.log
"screen done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c56.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c56s.done
