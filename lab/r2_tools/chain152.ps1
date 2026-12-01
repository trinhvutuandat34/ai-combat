# R4 loop cycle 3 (lab/R4_PLAN.md 6): evolve the adversary pool (48 new turning trackers, keep the 16 the leader
# bb_tim3k does worst against on b2b_dev4), then score the tracking-continuity candidates:
#   tt_hard1 x b2b_dev8 (disjoint seeds from the selection), non-fast pass scan, V23 --both base
#   tt_dev x b2b_dev4 non-fast pass scan (tt_scan.jsonl already holds V23 / tim3k)
#   funnel b2b_fun x b2b_dev4 fast floor (b2b_dev.jsonl already holds V23 / tim3k)
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$tim = "my_agents/_sweep/r4/bb_tim3k.yaml"
$c = "c3_pre5", "c3_pre4", "c3_apure", "c3_pre5_apure" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --fast --out lab/results/tt_evo1.jsonl --opps lab/archetypes/tt_evo1.txt --seeds lab/seeds/b2b_dev4.txt @bb $tim *> lab/results/tt_evo1.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/r2_tools/pick_hard.py lab/results/tt_evo1.jsonl --opps lab/archetypes/tt_evo1.txt --cand bb_tim3k --k 16 --out lab/archetypes/tt_hard1.txt *> lab/results/tt_hard1_pick.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/tt_hard1.jsonl --opps lab/archetypes/tt_hard1.txt --seeds lab/seeds/b2b_dev8.txt @bb --both my_agents/SUBMIT_apex_v23.yaml *> lab/results/tt_hard1_base.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/tt_hard1.jsonl --opps lab/archetypes/tt_hard1.txt --seeds lab/seeds/b2b_dev8.txt @bb $tim @c *> lab/results/tt_hard1.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c3_hard.done
& $py lab/league.py --out lab/results/tt_scan.jsonl --opps lab/archetypes/tt_dev.txt --seeds lab/seeds/b2b_dev4.txt @bb @c *> lab/results/r4c3_tt.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c3_tt.done
& $py lab/league.py --fast --out lab/results/b2b_dev.jsonl --opps lab/archetypes/b2b_fun.txt --seeds lab/seeds/b2b_dev4.txt @bb @c *> lab/results/r4c3_fun.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c3_fun.done
