# R4 cycle 52 exploration (lab/R4_PLAN.md 11-16 08:55; no verdict): c42_dl + 7 head-on aim variants on 72 unselected
# vbroad5 keys (lab/_chk/c52_x_cells.txt, random 52, 18 per cell), non-fast (pass scan) -> lab/results/c52_x.jsonl.
# Log lab/results/r4c52.log ; marker lab/results/r4c52x.done
param([int]$Workers = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$a = "c42_dl", "c52_gts", "c52_gtl2", "c52_gtl4", "c52_hos", "c52_hr8", "c52_hosgts", "c52_sh48" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
"explore start $(Get-Date) workers $Workers" | Out-File -Encoding ascii lab/results/r4c52.log
& $py lab/league.py --scenario back_to_back --workers $Workers --out lab/results/c52_x.jsonl --cells lab/_chk/c52_x_cells.txt @a *> lab/results/r4c52_x.log
"explore done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c52.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c52x.done
