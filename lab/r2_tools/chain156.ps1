# R4 loop generation 3 (lab/R4_PLAN.md 6): fresh tt_evo3 (mk_ttfam --slant, seed 20261226, 32: half the trackers fly
# a tight doctrine slant band) x b2b_dev8 non-fast: V23, tim3k, c5_c0reg, cycle-6 slant candidates (confirmation pool)
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "bb_tim3k", "c5_c0reg", "c6_s45", "c6_s4", "c6_r45", "c6_r4" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --out lab/results/tt_evo3.jsonl --opps lab/archetypes/tt_evo3.txt --seeds lab/seeds/b2b_dev8.txt @bb my_agents/SUBMIT_apex_v23.yaml @c *> lab/results/r4g3_evo3.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4g3_evo3.done
