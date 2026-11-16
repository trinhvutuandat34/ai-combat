# cycle 7 GATE (lab/R3_BF_PLAN.md 1b8 step 3, amendment 18:55): the one candidate picked by g7pick.py (validation
# rows only) plays the untouched gate pools into bf_gate7.jsonl, paired vs the V23-branch rows chain141 wrote.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
if (-not ((Test-Path lab/results/hf8_val.done) -and (Test-Path lab/results/g7b.done))) { "chain141 incomplete"; exit 3 }
$pick = & $py lab/r2_tools/g7pick.py 2> lab/results/g7pick.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
if (-not $pick) { "none" | Out-File lab/results/g7c.done; $labLock.ReleaseMutex(); exit 0 }
$c = "my_agents/_sweep/r4/$pick.yaml"
& $py lab/league.py --out lab/results/bf_gate7.jsonl --opps lab/archetypes/bf_test2lad.txt --seeds lab/seeds/bf_test2_8.txt --scenario butterfly --workers 8 --fast $c *> lab/results/g7c_lad.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/bf_gate7.jsonl --opps lab/archetypes/strong_test.txt --seeds lab/seeds/bf_test2_8.txt --scenario butterfly --workers 8 --fast $c *> lab/results/g7c_strong.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/bf_gate7.jsonl --opps lab/archetypes/gap_test.txt --seeds lab/seeds/bf_strat_test12.txt --scenario butterfly --workers 8 --fast $c *> lab/results/g7c_gap.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"$pick" | Out-File lab/results/g7c.done
$labLock.ReleaseMutex()
