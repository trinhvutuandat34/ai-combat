# cycle 7 (2026-10-27 analyst workflow, lab/R3_BF_PLAN.md 1b8): mk_r4 --hf candidates on the HARD screen (hard_scr x
# bf_dev6, both sides, V23 branch rows exist), then the deck-recovery candidate on the butterfly_low stress set.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$r4 = "my_agents/_sweep/r4"
$c = "$r4/hf10.yaml", "$r4/hf10_gb0.yaml", "$r4/hf12.yaml", "$r4/gl15.yaml", "$r4/dkst12.yaml", "$r4/tb05.yaml", "$r4/dw0.yaml", "$r4/gmin125.yaml"
& $py lab/league.py --out lab/results/bf_hard.jsonl --opps lab/archetypes/hard_scr.txt --seeds lab/seeds/bf_dev6.txt --both --scenario butterfly --workers 8 --fast @c *> lab/results/hf_hard.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/hf_hard.done
& $py lab/league.py --out lab/results/bf_low.jsonl --opps lab/archetypes/pmc_scr.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly_low --workers 8 --fast "$r4/dkst12.yaml" *> lab/results/hf_low.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/hf_low.done
$labLock.ReleaseMutex()
