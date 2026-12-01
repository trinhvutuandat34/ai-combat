# R4 cycle 46 blind stage T46 (lab/R4_PLAN.md 11-15 16:25; launch ONLY after the dn10 screen passes).
# c23_dl2dn and c46_dn10 x test3 x c46t_c0s8 (fresh c0 seeds) -> lab/results/c46_t3.jsonl (own file, no lab mutex).
# Log lab/results/r4c46.log (appended) ; marker lab/results/r4c46t.done
param([int]$Workers = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
"chain213 start $(Get-Date) workers $Workers" | Add-Content lab/results/r4c46.log
& $py lab/league.py --fast --scenario back_to_back --workers $Workers --out lab/results/c46_t3.jsonl --opps lab/archetypes/test3.txt --seeds lab/_chk/c46t_c0s8.txt my_agents/_sweep/r4/c23_dl2dn.yaml my_agents/_sweep/r4/c46_dn10.yaml *> lab/results/r4c46_t.log
"T46 done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c46.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c46t.done
