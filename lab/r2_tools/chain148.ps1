# R4 loop cycle 1 (lab/R4_PLAN.md 6): pass-1 levers on the adversarial turning-tracker pool, then the funnel floor.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "c1_reg", "c1_reg_m3k", "c1_reg_ti0", "c1_reg_tip", "c1_reg_r9k", "c1_reg_ti0_r9k" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
& $py lab/league.py --fast --out lab/results/tt_dev.jsonl --opps lab/archetypes/tt_dev.txt --seeds lab/seeds/b2b_dev4.txt --scenario back_to_back --workers 8 @c *> lab/results/r4c1_tt.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c1_tt.done
& $py lab/league.py --fast --out lab/results/b2b_dev.jsonl --opps lab/archetypes/b2b_fun.txt --seeds lab/seeds/b2b_dev4.txt --scenario back_to_back --workers 8 @c *> lab/results/r4c1_fun.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c1_fun.done
