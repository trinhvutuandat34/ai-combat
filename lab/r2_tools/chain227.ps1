# R4 cycle 52 mirror panel (lab/R4_PLAN.md 11-16 10:25; exploration, no verdict): 48 UNSELECTED mx keys of vbroad5
# (lab/_chk/c52_m_cells.txt, random 54, 12 per cell, not in c52_x / c52_v) - mirrors are the lab's closest thing to a
# foe that shoots back with our own aim. c42_dl, c52_sk35, c52_gw15, c52_sk35g, c52_sk35gw15, non-fast
# -> lab/results/c52_m.jsonl. Log lab/results/r4c52.log ; marker lab/results/r4c52m.done
param([int]$Workers = 3)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$a = "c42_dl", "c52_sk35", "c52_gw15", "c52_sk35g", "c52_sk35gw15" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
"mirror panel start $(Get-Date) workers $Workers" | Add-Content lab/results/r4c52.log
& $py lab/league.py --scenario back_to_back --workers $Workers --out lab/results/c52_m.jsonl --cells lab/_chk/c52_m_cells.txt @a *> lab/results/r4c52_m.log
"mirror panel done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c52.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c52m.done
