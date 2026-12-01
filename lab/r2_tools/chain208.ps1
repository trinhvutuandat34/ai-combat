# R4 cycle 46 screen (lab/R4_PLAN.md 11-15 12:55, pre-registered). Candidate rows only; the dl2dn base rows are the
# v3.13 rows already in lab/results/vbroad4.jsonl / vbroad5.jsonl on the SAME (opponent, seed, side) keys
# (lab/_chk/c46_vb4_cells.txt / c46_vb5_cells.txt = non-mx opponents). Own result files, so no lab mutex
# (the cycle 42 / 44 / 45 chains never read or write them). league.py resumes finished rows on relaunch.
#   1 c46_gm15 x vbroad4 c0 keys   2 c46_gm15 x vbroad5 keys (all cells)   3 c46_dn10 x vbroad4 c0 keys
# Log lab/results/r4c46.log ; marker lab/results/r4c46s.done
param([int]$Workers = 5)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$bb = "--fast", "--scenario", "back_to_back", "--workers", "$Workers"
$log = "lab/results/r4c46.log"
"start $(Get-Date) workers $Workers" | Out-File -Encoding ascii $log
& $py lab/league.py @bb --out lab/results/c46_vb4.jsonl --cells lab/_chk/c46_vb4_cells.txt my_agents/_sweep/r4/c46_gm15.yaml *> lab/results/r4c46_1.log
"step 1 done $(Get-Date) exit $LASTEXITCODE" | Add-Content $log
& $py lab/league.py @bb --out lab/results/c46_vb5.jsonl --cells lab/_chk/c46_vb5_cells.txt my_agents/_sweep/r4/c46_gm15.yaml *> lab/results/r4c46_2.log
"step 2 done $(Get-Date) exit $LASTEXITCODE" | Add-Content $log
& $py lab/league.py @bb --out lab/results/c46_vb4.jsonl --cells lab/_chk/c46_vb4_cells.txt my_agents/_sweep/r4/c46_dn10.yaml *> lab/results/r4c46_3.log
"step 3 done $(Get-Date) exit $LASTEXITCODE" | Add-Content $log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c46s.done
