# cycle 7 (lab/R3_BF_PLAN.md 1b8, amendment 18:55): VALIDATION for slot 2 = hf8_gb0 (gap_val x bf_strat_val12 sides
# alternating + bf_val3lad / strong_val x bf_val3_6), then the V23-branch rows of the one-shot GATE (bf_test2lad +
# strong_test x bf_test2_8, gap_test x bf_strat_test12) into bf_gate7.jsonl. The gated candidate's rows = chain142.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$r4 = "my_agents/_sweep/r4"
$c = "$r4/hf8_gb0.yaml"
& $py lab/league.py --out lab/results/bf_val4.jsonl --opps lab/archetypes/gap_val.txt --seeds lab/seeds/bf_strat_val12.txt --scenario butterfly --workers 8 --fast $c *> lab/results/hf8_gval.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/bf_val3.jsonl --opps lab/archetypes/bf_val3lad.txt --seeds lab/seeds/bf_val3_6.txt --scenario butterfly --workers 8 --fast $c *> lab/results/hf8_val3.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/bf_val3.jsonl --opps lab/archetypes/strong_val.txt --seeds lab/seeds/bf_val3_6.txt --scenario butterfly --workers 8 --fast $c *> lab/results/hf8_sval.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/hf8_val.done
$b = "$r4/bfc_oc_lo_hs.yaml"
& $py lab/league.py --out lab/results/bf_gate7.jsonl --opps lab/archetypes/bf_test2lad.txt --seeds lab/seeds/bf_test2_8.txt --scenario butterfly --workers 8 --fast $b *> lab/results/g7b_lad.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/bf_gate7.jsonl --opps lab/archetypes/strong_test.txt --seeds lab/seeds/bf_test2_8.txt --scenario butterfly --workers 8 --fast $b *> lab/results/g7b_strong.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/bf_gate7.jsonl --opps lab/archetypes/gap_test.txt --seeds lab/seeds/bf_strat_test12.txt --scenario butterfly --workers 8 --fast $b *> lab/results/g7b_gap.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/g7b.done
$labLock.ReleaseMutex()
