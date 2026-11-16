# R4 loop cycle 14 (lab/R4_PLAN.md, 11-06): c14_s45fb10 = c12_s45 + stable deck recovery only with the foe >= 1,000 ft
#   below (mk_r4.py --r4c14), same pools as chain163/164; then tt_hard3 x dev4c_eval --both for the 4 finalists
#   (resumes the 218 chain165 rows).
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "my_agents/_sweep/r4/c14_s45fb10.yaml"
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --out lab/results/tt_evo3.jsonl --opps lab/archetypes/tt_evo3.txt --seeds lab/seeds/b2b_dev8.txt @bb $c *> lab/results/r4c14_evo3.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/hx1.jsonl --opps lab/archetypes/hx1.txt --seeds lab/_chk/dev4b.txt --both @bb $c *> lab/results/r4c14_hx1.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c14_hx1.done
& $py lab/league.py --out lab/results/tt_hard1.jsonl --opps lab/archetypes/tt_hard1.txt --seeds lab/seeds/b2b_dev8.txt @bb $c *> lab/results/r4c14_hard1.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/_chk/h2.jsonl --opps lab/archetypes/tt_hard2.txt --seeds lab/_chk/dev4b.txt @bb $c *> lab/results/r4c14_hard2.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/tt_evo2.jsonl --opps lab/archetypes/tt_evo2.txt --seeds lab/seeds/b2b_dev8.txt @bb $c *> lab/results/r4c14_evo2.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c14.done
$f = "c7_r4nlf8", "c12_s45", "c13_s45ds", "c14_s45fb10" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
& $py lab/league.py --out lab/results/tt_hard3.jsonl --opps lab/archetypes/tt_hard3.txt --seeds lab/_chk/dev4c_eval.txt --both @bb @f *> lab/results/r4c14_hard3.log
"exit $LASTEXITCODE" | Out-File lab/results/r4c14_hard3.done
