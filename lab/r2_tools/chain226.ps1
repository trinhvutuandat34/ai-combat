# R4 cycle 52 exploration 3 (lab/R4_PLAN.md 11-16 10:25; no verdict): latched skip-the-pull candidates first, then the
# doctrine-band arms, on the same 72 unselected keys (lab/_chk/c52_x_cells.txt), non-fast -> lab/results/c52_x.jsonl.
# Replaces chain224 (stopped after hh35 / hh35g; hh2 / hh5 dropped) and chain225 (never launched).
# Log lab/results/r4c52.log ; marker lab/results/r4c52z.done
param([int]$Workers = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$a = "c52_sk35", "c52_sk35g", "c52_sk2", "c52_s5560", "c52_s40", "c52_sk5" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
"explore 3 start $(Get-Date) workers $Workers" | Add-Content lab/results/r4c52.log
& $py lab/league.py --scenario back_to_back --workers $Workers --out lab/results/c52_x.jsonl --cells lab/_chk/c52_x_cells.txt @a *> lab/results/r4c52_z.log
"explore 3 done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c52.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c52z.done
