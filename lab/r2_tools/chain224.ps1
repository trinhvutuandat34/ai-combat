# R4 cycle 52 exploration 2 (lab/R4_PLAN.md 11-16 10:00; no verdict): the initial-pull candidates on the same 72
# unselected keys (lab/_chk/c52_x_cells.txt; c42_dl rows already there), non-fast -> lab/results/c52_x.jsonl.
# Waits for chain223 (r4c52x.done). Log lab/results/r4c52.log ; marker lab/results/r4c52y.done
param([int]$Workers = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
while (-not (Test-Path lab/results/r4c52x.done)) { Start-Sleep -Seconds 20 }
$a = "c52_hh35", "c52_hh35g", "c52_s40", "c52_hh2", "c52_hh5", "c52_s5560" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
"explore 2 start $(Get-Date) workers $Workers" | Add-Content lab/results/r4c52.log
& $py lab/league.py --scenario back_to_back --workers $Workers --out lab/results/c52_x.jsonl --cells lab/_chk/c52_x_cells.txt @a *> lab/results/r4c52_y.log
"explore 2 done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c52.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c52y.done
