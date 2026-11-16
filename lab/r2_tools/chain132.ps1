# R4 screen 1 (lab/R4_PLAN.md 4): ApexV23 / ApexV20 baseline on the rest of the funnel (b2b_dev part, both sides), then
# gen_bb1 turn-around candidates on the funnel b2b_fun x b2b_dev4 (alternating sides). Waits for chain131 (lab mutex).
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/league.py --fast --out lab/results/b2b_dev.jsonl --opps lab/archetypes/b2b_fun.txt --seeds lab/seeds/b2b_dev4.txt --scenario back_to_back --both --workers 8 my_agents/SUBMIT_apex_v23.yaml my_agents/SUBMIT_apex_v20.yaml *> lab/results/b2b_base2.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/b2b_base.done
$c = "bb_ti0", "bb_tim3k", "bb_tip15", "bb_tilead", "bb_tiab", "bb_tisus", "bb_cell", "bb_noti" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
& $py lab/league.py --fast --out lab/results/b2b_dev.jsonl --opps lab/archetypes/b2b_fun.txt --seeds lab/seeds/b2b_dev4.txt --scenario back_to_back --workers 8 @c *> lab/results/b2b_s1.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/b2b_s1.done
