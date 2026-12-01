# R4 loop cycle 12 (lab/R4_PLAN.md, 11-06): doctrine initial-pull band for head-on nose precision (mk_r4.py --r4c12).
#   tt_evo3 first (c6_r45's band collapsed there in c3; c7_r4nlf8 baseline rows added), then hard1, hard2, the
#   head-on-precise self-play pool hx1 (--both on dev4b), then tt_evo2. c7_r4nlf8 rows already exist except evo3/hx1.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c12 = "c12_s45", "c12_s45a150", "c12_s45a150g6" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
$base = "my_agents/_sweep/r4/c7_r4nlf8.yaml"
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --out lab/results/tt_evo3.jsonl --opps lab/archetypes/tt_evo3.txt --seeds lab/seeds/b2b_dev8.txt @bb $base @c12 *> lab/results/r4c12_evo3.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c12_evo3.done
& $py lab/league.py --out lab/results/tt_hard1.jsonl --opps lab/archetypes/tt_hard1.txt --seeds lab/seeds/b2b_dev8.txt @bb @c12 *> lab/results/r4c12_hard1.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/_chk/h2.jsonl --opps lab/archetypes/tt_hard2.txt --seeds lab/_chk/dev4b.txt @bb @c12 *> lab/results/r4c12_hard2.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/hx1.jsonl --opps lab/archetypes/hx1.txt --seeds lab/_chk/dev4b.txt --both @bb $base @c12 *> lab/results/r4c12_hx1.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c12_hx1.done
& $py lab/league.py --out lab/results/tt_evo2.jsonl --opps lab/archetypes/tt_evo2.txt --seeds lab/seeds/b2b_dev8.txt @bb @c12 *> lab/results/r4c12_evo2.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c12.done
