# R4 cycle 46 screen, reordered 11-15 14:10 (lab/R4_PLAN.md; rule unchanged). Replaces chain208 (stopped at 776 /
# 1,792 gm15 rows, interim d -0.017). Order now: 1 c46_dn10 x vbroad4 c0 keys, 2 the rest of c46_gm15 x vbroad4 c0
# keys (league resumes finished rows). gm15 x vbroad5 (all cells) is run by hand only if gm15 passes (a).
# Log lab/results/r4c46.log (appended) ; marker lab/results/r4c46s.done
param([int]$Workers = 5)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$bb = "--fast", "--scenario", "back_to_back", "--workers", "$Workers"
$log = "lab/results/r4c46.log"
"chain209 start $(Get-Date) workers $Workers" | Add-Content $log
& $py lab/league.py @bb --out lab/results/c46_vb4.jsonl --cells lab/_chk/c46_vb4_cells.txt my_agents/_sweep/r4/c46_dn10.yaml *> lab/results/r4c46_3.log
"dn10 vb4 done $(Get-Date) exit $LASTEXITCODE" | Add-Content $log
& $py lab/league.py @bb --out lab/results/c46_vb4.jsonl --cells lab/_chk/c46_vb4_cells.txt my_agents/_sweep/r4/c46_gm15.yaml *> lab/results/r4c46_1b.log
"gm15 vb4 done $(Get-Date) exit $LASTEXITCODE" | Add-Content $log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c46s.done
