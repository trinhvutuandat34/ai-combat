# cycle 32 screen (lab/R4_PLAN.md 11-09): c32_ll40 / c32_ll45 (low level-off) on vbroad x vb8 -> lab/results/c32vb.jsonl
# (c23_dl2dn rows pre-copied from vbroad.jsonl, resume by hash -> only the c32 games play). Runs IN PARALLEL with
# chain192 on purpose (no lab mutex: separate results file, mk_r4 not re-run here).
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$bb = "--scenario", "back_to_back", "--workers", "8"
$c = "c23_dl2dn", "c32_ll40", "c32_ll45" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
& $py lab/league.py --out lab/results/c32vb.jsonl --opps lab/archetypes/vbroad.txt --seeds lab/_chk/vb8.txt @bb @c *> lab/results/r4c32_vb.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c32.done
