# rule v2s (c) / (d) checks (lab/R4_PLAN.md 11-09 10:15): c30_c2lo / c32_ll40 / c32_ll45 on sdk_ex x sx8 (dl2dn rows
# from chain186 resume by hash) -> lab/results/sdk_ex.jsonl -> r4sx30.done. Small (216 g); parallel, no mutex
# (nothing else writes sdk_ex.jsonl).
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$bb = "--scenario", "back_to_back", "--workers", "4"
$c = "c23_dl2dn", "c30_c2lo", "c32_ll40", "c32_ll45" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
& $py lab/league.py --out lab/results/sdk_ex.jsonl --opps lab/archetypes/sdk_ex.txt --seeds lab/_chk/sx8.txt @bb @c *> lab/results/r4sx30.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4sx30.done
