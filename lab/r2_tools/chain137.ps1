# cycle 7 (lab/R3_BF_PLAN.md 1b8): V23 branch baseline on the NEW gap_dev pool (gap families, both sides) -> weakness
# profile per family; queued behind chain136 by the lab mutex.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/league.py --out lab/results/bf_gap.jsonl --opps lab/archetypes/gap_dev.txt --seeds lab/seeds/bf_dev6.txt --both --scenario butterfly --workers 8 --fast my_agents/_sweep/r4/bfc_oc_lo_hs.yaml *> lab/results/gap_base.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/gap_base.done
$labLock.ReleaseMutex()
