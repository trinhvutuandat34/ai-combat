# R4 loop cycle 15 (lab/R4_PLAN.md, 11-07): fighting_kts_hi 350 / 360 on c14_s45fb10 (mk_r4.py --r4c15).
#   New gen-5 pool tt_evo4 (mk_ttfam --slant --floor --speed, seed 20261231) x dev8d (new seeds), hx2 x dev4d --both,
#   then tt_hard3 x dev4c_eval --both, tt_evo3 x b2b_dev8. Paused gauntlet chain167 resumes later (rows kept).
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "c14_s45fb10", "c15_fk350", "c15_fk360" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --out lab/results/tt_evo4.jsonl --opps lab/archetypes/tt_evo4.txt --seeds lab/_chk/dev8d.txt @bb @c *> lab/results/r4c15_evo4.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c15_evo4.done
& $py lab/league.py --out lab/results/hx2.jsonl --opps lab/archetypes/hx2.txt --seeds lab/_chk/dev4d.txt --both @bb @c *> lab/results/r4c15_hx2.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c15_hx2.done
& $py lab/league.py --out lab/results/tt_hard3.jsonl --opps lab/archetypes/tt_hard3.txt --seeds lab/_chk/dev4c_eval.txt --both @bb @c *> lab/results/r4c15_hard3.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/tt_evo3.jsonl --opps lab/archetypes/tt_evo3.txt --seeds lab/seeds/b2b_dev8.txt @bb @c *> lab/results/r4c15_evo3.log
"exit $LASTEXITCODE" | Out-File lab/results/r4c15.done
