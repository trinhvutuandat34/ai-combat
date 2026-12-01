# R4 loop cycle 9 (lab/R4_PLAN.md, 11-06): deck_press on c7_r4nlf8 (c9_dp4, c9_dp5) on all four dev pools:
#   tt_evo2 + tt_hard1 x b2b_dev8, tt_evo4 x b2b_dev8b, tt_hard2 x dev4b (c7_r4nlf8 rows already in each file)
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c9 = "c9_dp4", "c9_dp5" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --out lab/results/tt_evo2.jsonl --opps lab/archetypes/tt_evo2.txt --seeds lab/seeds/b2b_dev8.txt @bb @c9 *> lab/results/r4c9_evo2.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c9_evo2.done
& $py lab/league.py --out lab/results/tt_hard1.jsonl --opps lab/archetypes/tt_hard1.txt --seeds lab/seeds/b2b_dev8.txt @bb @c9 *> lab/results/r4c9_hard1.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/tt_evo4.jsonl --opps lab/archetypes/tt_evo4.txt --seeds lab/seeds/b2b_dev8b.txt @bb @c9 *> lab/results/r4c9_evo4.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/_chk/h2.jsonl --opps lab/archetypes/tt_hard2.txt --seeds lab/_chk/dev4b.txt @bb @c9 *> lab/results/r4c9_hard2.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c9.done
