# R4 loop cycle 1 diagnosis (lab/R4_PLAN.md 6): pass scan (non-fast) of V23, bb_tim3k, bb_horeg, bb_t3reg on
# tt_dev x b2b_dev4 - why the two pass-1 fixes do not add (combos below both parents on every pool).
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$o = "--out", "lab/results/tt_scan.jsonl", "--opps", "lab/archetypes/tt_dev.txt", "--seeds", "lab/seeds/b2b_dev4.txt", "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py @o --both my_agents/SUBMIT_apex_v23.yaml *> lab/results/tt_scan_base.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$c = "bb_tim3k", "bb_horeg", "bb_t3reg" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
& $py lab/league.py @o @c *> lab/results/tt_scan.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/tt_scan.done
