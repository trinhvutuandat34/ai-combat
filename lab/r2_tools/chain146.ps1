# R4 stage 2 (lab/R4_PLAN.md log 11-03 17:35), replaces chain144's stage-2 part with the screen-3 winners added and
# the strongest screens first: ApexV23 base --both, then bb_tim3k / bb_hoban / bb_hobl (marker b2b_st2a.done), then the
# other d > 0 screens (b2b_st2.done). All on b2b_fun x b2b_dev8 into lab/results/b2b_st2.jsonl.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$st2 = "--fast", "--out", "lab/results/b2b_st2.jsonl", "--opps", "lab/archetypes/b2b_fun.txt", "--seeds", "lab/seeds/b2b_dev8.txt", "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py @st2 --both my_agents/SUBMIT_apex_v23.yaml *> lab/results/b2b_st2base.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/b2b_st2base.done
$c = "bb_tim3k", "bb_hoban", "bb_hobl" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
& $py lab/league.py @st2 @c *> lab/results/b2b_st2a.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/b2b_st2a.done
$c = "bb_horeg", "bb_t3ban", "bb_tilead", "bb_noti", "bb_tiab", "bb_ti0", "bb_cell" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
& $py lab/league.py @st2 @c *> lab/results/b2b_st2.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/b2b_st2.done
