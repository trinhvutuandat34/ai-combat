# chain291 = EVO1 games: rc3_b2b9 vs lab/archetypes/evo1.txt (64 doctrine mutants of the 16 hardest non-mut SCAN1 opponents)
# (lab/FINALS_PLAN.md 11-23 00:55 "EVO1"; discovery, rules registered before any EVO1 game). --fast, rc3_b2b9 only.
# Select: HARD1 (pick_hard rule over parents + children). Log lab/results/evo1.log ; marker lab/results/evo1.done
param([int]$Workers = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$k = "lab/_chk"
$c = "my_agents/_sweep/finals/rc3/rc3_b2b9.yaml"
$o = "--workers", "$Workers", "--fast", "--opps", "lab/archetypes/evo1.txt"
"evo1 (chain291) start $(Get-Date)" | Add-Content lab/results/evo1.log
$rc = 0
& $py lab/league.py --scenario neutral_duel @o --seeds $k/evo1_neu_seeds.txt --out lab/results/evo1_neu.jsonl $c *> lab/results/evo1_neu.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario butterfly @o --seeds $k/evo1_bf_seeds.txt --out lab/results/evo1_bf.jsonl $c *> lab/results/evo1_bf.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario back_to_back @o --seeds $k/evo1_b2b_seeds.txt --out lab/results/evo1_b2b.jsonl $c *> lab/results/evo1_b2b.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario perch_offense --side blue @o --seeds $k/evo1_pp_seeds.txt --out lab/results/evo1_patt.jsonl $c *> lab/results/evo1_patt.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario perch_offense --side red @o --seeds $k/evo1_pp_seeds.txt --out lab/results/evo1_pdef.jsonl $c *> lab/results/evo1_pdef.log; $rc += $LASTEXITCODE
"evo1 done $(Get-Date) exit sum $rc" | Add-Content lab/results/evo1.log
"exit $rc" | Out-File -Encoding ascii lab/results/evo1.done
