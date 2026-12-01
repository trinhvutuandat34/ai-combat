# R4 cycle 46 screen, dn10 arm only (lab/R4_PLAN.md 11-15 12:55 rule, 16:05 note): resumes c46_dn10 x vbroad4 c0 keys
# (league skips finished rows). gm15 arm abandoned at 782 / 1,792 (interim d -0.017, no verdict).
# Log lab/results/r4c46.log (appended) ; marker lab/results/r4c46dn.done
param([int]$Workers = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
"chain212 start $(Get-Date) workers $Workers" | Add-Content lab/results/r4c46.log
& $py lab/league.py --fast --scenario back_to_back --workers $Workers --out lab/results/c46_vb4.jsonl --cells lab/_chk/c46_vb4_cells.txt my_agents/_sweep/r4/c46_dn10.yaml *> lab/results/r4c46_3.log
"dn10 vb4 done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c46.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c46dn.done
