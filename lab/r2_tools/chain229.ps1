# R4 cycle 52 CONFIRMATION (lab/R4_PLAN.md 11-16 08:55 rule; pick c52_sk35 named 10:40): c42_dl + c52_sk35 on the 240
# pre-drawn unselected keys lab/_chk/c52_v_cells.txt (random 53, 60 per cell), non-fast -> lab/results/c52_v.jsonl.
# Log lab/results/r4c52.log ; marker lab/results/r4c52v.done
param([int]$Workers = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
"confirmation start $(Get-Date) workers $Workers" | Add-Content lab/results/r4c52.log
& $py lab/league.py --scenario back_to_back --workers $Workers --out lab/results/c52_v.jsonl --cells lab/_chk/c52_v_cells.txt my_agents/_sweep/r4/c42_dl.yaml my_agents/_sweep/r4/c52_sk35.yaml *> lab/results/r4c52_v.log
"confirmation done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c52.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c52v.done
