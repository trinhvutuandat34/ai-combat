# R4 loop cycle 6 (lab/R4_PLAN.md 6): doctrine slant band (global) on c5_c0reg / all-cells regulated head-on.
#   tt_hard1 x b2b_dev8 and tt_evo2 x b2b_dev8, non-fast pass scan (both files hold V23 / tim3k / c5_c0reg rows)
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "c6_s45", "c6_s4", "c6_r45", "c6_r4" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --out lab/results/tt_evo2.jsonl --opps lab/archetypes/tt_evo2.txt --seeds lab/seeds/b2b_dev8.txt @bb @c *> lab/results/r4c6_evo2.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c6_evo2.done
& $py lab/league.py --out lab/results/tt_hard1.jsonl --opps lab/archetypes/tt_hard1.txt --seeds lab/seeds/b2b_dev8.txt @bb @c *> lab/results/r4c6_hard.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c6_hard.done
