# cycle 7 screen step 1 (lab/R3_BF_PLAN.md 1b8) for the hard-screen winners hf10 / hf10_gb0: gap_dev x bf_dev6 (both
# sides; V23 branch rows from chain137) and the broad pmc_scr x bf_fun4 (V23 branch rows exist); then the ho_fine
# threshold neighbours hf8_gb0 / hf9_gb0 on the hard screen (knife-edge check: ATA 12 was -0.008).
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$r4 = "my_agents/_sweep/r4"
$c = "$r4/hf10.yaml", "$r4/hf10_gb0.yaml"
& $py lab/league.py --out lab/results/bf_gap.jsonl --opps lab/archetypes/gap_dev.txt --seeds lab/seeds/bf_dev6.txt --both --scenario butterfly --workers 8 --fast @c *> lab/results/hf_gap.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/hf_gap.done
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/pmc_scr.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 --fast @c *> lab/results/hf_broad.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/hf_broad.done
$n = "$r4/hf8_gb0.yaml", "$r4/hf9_gb0.yaml"
& $py lab/league.py --out lab/results/bf_hard.jsonl --opps lab/archetypes/hard_scr.txt --seeds lab/seeds/bf_dev6.txt --both --scenario butterfly --workers 8 --fast @n *> lab/results/hf_nb.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/hf_nb.done
$labLock.ReleaseMutex()
