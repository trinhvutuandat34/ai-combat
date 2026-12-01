# R4 loop cycle 23 (lab/R4_PLAN.md, 11-08): validate the cycle-22 opener leaders on validation pools cycle 22 never
#   saw, vs c14_s45fb10 (rows reused by hash): dl2a / dl3f / dn25c0 + combos gdl2a (dl2a + sh47gm13 doctrine) / dl2dn
#   (dl2a, c0 = dn25c0); sh47gm13 on mx1t for the comparison. One side. Stages: tt_evo3 x b2b_dev8, mx2k x kx16,
#   mx1t x ho8f; then the two combos on the cycle-22 screen pools (interaction check). Waits on the lab mutex.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/r2_tools/mk_r4.py --r4c23 *> lab/results/r4c23_gen.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$c = "c14_s45fb10", "c22_dl2a", "c22_dl3f", "c22_dn25c0", "c23_gdl2a", "c23_dl2dn" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
$cg = "c14_s45fb10", "c19_sh47gm13", "c22_dl2a", "c22_dl3f", "c22_dn25c0", "c23_gdl2a", "c23_dl2dn" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
$cx = "c14_s45fb10", "c23_gdl2a", "c23_dl2dn" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --out lab/results/tt_evo3.jsonl --opps lab/archetypes/tt_evo3.txt --seeds lab/seeds/b2b_dev8.txt @bb @c *> lab/results/r4c23_evo3.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/mx2k.jsonl --opps lab/archetypes/mx2k.txt --seeds lab/_chk/kx16.txt @bb @c *> lab/results/r4c23_mx2k.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/mx1t.jsonl --opps lab/archetypes/mx1t.txt --seeds lab/_chk/ho8f.txt @bb @cg *> lab/results/r4c23_mx1t.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/mx1h.jsonl --opps lab/archetypes/mx1h.txt --seeds lab/_chk/dev4e.txt @bb @cx *> lab/results/r4c23_mx1h.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/hx2.jsonl --opps lab/archetypes/hx2.txt --seeds lab/_chk/dev4d.txt @bb @cx *> lab/results/r4c23_hx2.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/tt_hard3.jsonl --opps lab/archetypes/tt_hard3.txt --seeds lab/_chk/dev4c_eval.txt @bb @cx *> lab/results/r4c23_hard3.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c23.done
