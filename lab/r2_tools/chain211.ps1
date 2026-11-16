# R4 cycle 47 T, the blind stage (lab/R4_PLAN.md 11-15 14:50; launch ONLY after V passes).
#   1 c23_dl2dn x test3 x c2s45 with chain207's exact league arguments -> lab/results/test3.jsonl (deterministic base
#     rows; chain207 skips them later). Must be finished before chain207 starts (it holds the lab mutex then).
#   2 c35_c2nd, same arguments -> lab/results/c47_t3.jsonl
# Log lab/results/r4c47.log (appended) ; marker lab/results/r4c47t.done
param([int]$Workers = 5)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$bb = "--scenario", "back_to_back", "--workers", "$Workers"
$log = "lab/results/r4c47.log"
"T start $(Get-Date) workers $Workers" | Add-Content $log
& $py lab/league.py --fast --out lab/results/test3.jsonl --opps lab/archetypes/test3.txt --seeds lab/_chk/c2s45.txt @bb my_agents/_sweep/r4/c23_dl2dn.yaml *> lab/results/r4c47_t_base.log
"T base done $(Get-Date) exit $LASTEXITCODE" | Add-Content $log
& $py lab/league.py --fast --out lab/results/c47_t3.jsonl --opps lab/archetypes/test3.txt --seeds lab/_chk/c2s45.txt @bb my_agents/_sweep/r4/c35_c2nd.yaml *> lab/results/r4c47_t_cand.log
"T cand done $(Get-Date) exit $LASTEXITCODE" | Add-Content $log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c47t.done
