# R4 loop cycle 16 (lab/R4_PLAN.md, 11-07): low yo-yo gated high (mk_r4.py --r4c16) on c14_s45fb10.
#   mx1h x dev4e --both (evolved, seeds unseen by the pick), hx2 x dev4d --both, tt_hard3 x dev4c_eval --both,
#   tt_evo3 x b2b_dev8 (regression). Base / c15_fk360 rows are reused by hash.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "c14_s45fb10", "c15_fk360", "c16_yo8", "c16_yo6", "c16_yo8fk" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --out lab/results/mx1h.jsonl --opps lab/archetypes/mx1h.txt --seeds lab/_chk/dev4e.txt --both @bb @c *> lab/results/r4c16_mx1h.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c16_mx1h.done
& $py lab/league.py --out lab/results/hx2.jsonl --opps lab/archetypes/hx2.txt --seeds lab/_chk/dev4d.txt --both @bb @c *> lab/results/r4c16_hx2.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c16_hx2.done
& $py lab/league.py --out lab/results/tt_hard3.jsonl --opps lab/archetypes/tt_hard3.txt --seeds lab/_chk/dev4c_eval.txt --both @bb @c *> lab/results/r4c16_hard3.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/tt_evo3.jsonl --opps lab/archetypes/tt_evo3.txt --seeds lab/seeds/b2b_dev8.txt @bb @c *> lab/results/r4c16_evo3.log
"exit $LASTEXITCODE" | Out-File lab/results/r4c16.done
