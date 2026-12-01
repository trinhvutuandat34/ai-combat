# cycle 35 checks (lab/R4_PLAN.md 11-09 14:10): c35_c2nd on sdk_ex x sx8 (v2s (c1)/(d)), then the c2 slice
# lab/_chk/c2u12 x vbroad2 for c23_dl2dn / c35_c2nd -> lab/results/c2u.jsonl -> r4c35.done. Parallel, no lab mutex.
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$bb = "--scenario", "back_to_back", "--workers", "8"
$c = "c23_dl2dn", "c35_c2nd" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
& $py lab/league.py --out lab/results/sdk_ex.jsonl --opps lab/archetypes/sdk_ex.txt --seeds lab/_chk/sx8.txt @bb @c *> lab/results/r4sx35.log
& $py lab/league.py --out lab/results/c2u.jsonl --opps lab/archetypes/vbroad2.txt --seeds lab/_chk/c2u12.txt @bb @c *> lab/results/r4c35.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c35.done
