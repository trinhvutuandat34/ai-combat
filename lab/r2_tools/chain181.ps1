# R4 loop cycle 24 (lab/R4_PLAN.md, 11-08): fresh adversaries + one-change variants on c23_dl2dn.
#   1. Evolve: mx3 (mutate.py seed 1112, gen 4 from the delay / nose-low opener family + c14 + mx2 killers, 40) vs
#      c23_dl2dn x lab/_chk/mx3pick8.txt -> pick_hard k 16 -> lab/archetypes/mx3h.txt.
#   2. Screen (one side, unseen seeds): c14 (before) / c23_dl2dn (base) / c24_c3nd / c24_dl1lo / c24_dg5 on
#      mx3h x mx3e16 (unseen by the pick), mx1t x v24s8, tt_evo3 x v24s8. Waits on the lab mutex (after chain180).
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/r2_tools/mk_r4.py --r4c24 *> lab/results/r4c24_gen.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --out lab/results/mx3.jsonl --opps lab/archetypes/mx3.txt --seeds lab/_chk/mx3pick8.txt @bb my_agents/_sweep/r4/c23_dl2dn.yaml *> lab/results/r4c24_mx3pick.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/r2_tools/pick_hard.py lab/results/mx3.jsonl --opps lab/archetypes/mx3.txt --cand c23_dl2dn --k 16 --out lab/archetypes/mx3h.txt *> lab/results/r4c24_pick.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$c = "c14_s45fb10", "c23_dl2dn", "c24_c3nd", "c24_dl1lo", "c24_dg5" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
& $py lab/league.py --out lab/results/mx3h.jsonl --opps lab/archetypes/mx3h.txt --seeds lab/_chk/mx3e16.txt @bb @c *> lab/results/r4c24_mx3h.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/mx1t.jsonl --opps lab/archetypes/mx1t.txt --seeds lab/_chk/v24s8.txt @bb @c *> lab/results/r4c24_mx1t.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/tt_evo3.jsonl --opps lab/archetypes/tt_evo3.txt --seeds lab/_chk/v24s8.txt @bb @c *> lab/results/r4c24_evo3.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c24.done
