# R4 loop cycle 7 (lab/R4_PLAN.md, 11-05): no-level_descend (7b), deck lookahead (7c), backoff floor. Waits for chain157 (cycle-6 batch) to exit.
#   tt_evo4 (generation 4: slant + floor dimensions) x b2b_dev8b (fresh seeds) non-fast: V23 --both base, then
#   c5_c0reg, c6_s45, c6_r45 and c7_*; then c7_* on tt_evo2 + tt_hard1 x b2b_dev8 (cycle-6 pools, for comparison)
param([int]$WaitPid = 7060)
while (Get-Process -Id $WaitPid -ErrorAction SilentlyContinue) { Start-Sleep 60 }
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$r4 = "my_agents/_sweep/r4"
$c7 = "c7_r4nl", "c7_r4nl_dl4", "c7_r4nl_dl5", "c7_r45nl", "c7_r4nlf8", "c7_r4f8", "c7_f8" | ForEach-Object { "$r4/$_.yaml" }
$old = "c5_c0reg", "c6_s45", "c6_r45", "c6_r4" | ForEach-Object { "$r4/$_.yaml" }
$bb = "--scenario", "back_to_back", "--workers", "8"
$e4 = "--out", "lab/results/tt_evo4.jsonl", "--opps", "lab/archetypes/tt_evo4.txt", "--seeds", "lab/seeds/b2b_dev8b.txt"
& $py lab/league.py @e4 @bb --both my_agents/SUBMIT_apex_v23.yaml *> lab/results/r4c7_evo4_base.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py @e4 @bb @old @c7 *> lab/results/r4c7_evo4.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c7_evo4.done
& $py lab/league.py --out lab/results/tt_evo2.jsonl --opps lab/archetypes/tt_evo2.txt --seeds lab/seeds/b2b_dev8.txt @bb @c7 *> lab/results/r4c7_evo2.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/tt_hard1.jsonl --opps lab/archetypes/tt_hard1.txt --seeds lab/seeds/b2b_dev8.txt @bb @c7 *> lab/results/r4c7_hard.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c7_hard.done
