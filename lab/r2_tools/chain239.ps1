# R4 extra validation of the final c55_ua300urgh vs V (lab/R4_PLAN.md 11-16 18:34): N2 keys (600, fast) ->
# lab/results/n2_c55.jsonl ; runner pool run1 x fresh seeds run_s4c (192, fast) -> lab/results/c54_run.jsonl.
# Log lab/results/r4c55.log ; marker lab/results/r4c55x.done
param([int]$Workers = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$bb = "--fast", "--scenario", "back_to_back", "--workers", "$Workers"
"extra start $(Get-Date) workers $Workers" | Add-Content lab/results/r4c55.log
& $py lab/league.py @bb --out lab/results/c54_run.jsonl --opps lab/archetypes/run1.txt --seeds lab/_chk/run_s4c.txt my_agents/_sweep/r4/c55_ua300urgh.yaml *> lab/results/r4c55_x1.log
"extra runner done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c55.log
& $py lab/league.py @bb --out lab/results/n2_c55.jsonl --cells lab/_chk/n2_cells.txt my_agents/_sweep/r4/c55_ua300urgh.yaml *> lab/results/r4c55_x2.log
"extra N2 done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c55.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c55x.done
