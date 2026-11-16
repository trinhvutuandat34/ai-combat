# R4 screen 3 (lab/R4_PLAN.md log 11-03): head-on pass candidates (gen_bb3 bb_horeg + gen_bb4 foe-bank switch) on the
# funnel b2b_fun x b2b_dev4 (alternating sides), then stage 2 (b2b_fun x b2b_dev8): ApexV23 base --both, then the
# screen-1 winners (d > 0) alternating. Stage-2 rows go to their own file (r3score has no seed filter).
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "bb_horeg", "bb_hoban", "bb_hob30", "bb_hobl", "bb_t3ban" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
& $py lab/league.py --fast --out lab/results/b2b_dev.jsonl --opps lab/archetypes/b2b_fun.txt --seeds lab/seeds/b2b_dev4.txt --scenario back_to_back --workers 8 @c *> lab/results/b2b_s3.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/b2b_s3.done
& $py lab/league.py --fast --out lab/results/b2b_st2.jsonl --opps lab/archetypes/b2b_fun.txt --seeds lab/seeds/b2b_dev8.txt --scenario back_to_back --both --workers 8 my_agents/SUBMIT_apex_v23.yaml *> lab/results/b2b_st2base.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/b2b_st2base.done
$c = "bb_tim3k", "bb_tilead", "bb_noti", "bb_tiab", "bb_ti0", "bb_cell" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
& $py lab/league.py --fast --out lab/results/b2b_st2.jsonl --opps lab/archetypes/b2b_fun.txt --seeds lab/seeds/b2b_dev8.txt --scenario back_to_back --workers 8 @c *> lab/results/b2b_st2.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/b2b_st2.done
