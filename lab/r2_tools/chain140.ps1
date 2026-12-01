# cycle 7 (lab/R3_BF_PLAN.md 1b8, amendment 16:45): hf8_gb0 step 1 (gap_dev both sides + broad pmc_scr x bf_fun4), then
# VALIDATION for the V23 branch + hf10_gb0: fresh gap_val x bf_strat_val12 (sides alternating) + bf_val3lad / strong_val
# x bf_val3_6 (3rd use, reported separately). Slot 2 (hf8_gb0 or hf10) is validated by chain141 once step 1 is read.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$r4 = "my_agents/_sweep/r4"
& $py lab/league.py --out lab/results/bf_gap.jsonl --opps lab/archetypes/gap_dev.txt --seeds lab/seeds/bf_dev6.txt --both --scenario butterfly --workers 8 --fast "$r4/hf8_gb0.yaml" *> lab/results/hf8_gap.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/pmc_scr.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 --fast "$r4/hf8_gb0.yaml" *> lab/results/hf8_broad.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/hf8_s1.done
$c = "$r4/bfc_oc_lo_hs.yaml", "$r4/hf10_gb0.yaml"
& $py lab/league.py --out lab/results/bf_val4.jsonl --opps lab/archetypes/gap_val.txt --seeds lab/seeds/bf_strat_val12.txt --scenario butterfly --workers 8 --fast @c *> lab/results/hf_gval.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/bf_val3.jsonl --opps lab/archetypes/bf_val3lad.txt --seeds lab/seeds/bf_val3_6.txt --scenario butterfly --workers 8 --fast @c *> lab/results/hf_val3.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/bf_val3.jsonl --opps lab/archetypes/strong_val.txt --seeds lab/seeds/bf_val3_6.txt --scenario butterfly --workers 8 --fast @c *> lab/results/hf_sval.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/hf_val.done
$labLock.ReleaseMutex()
