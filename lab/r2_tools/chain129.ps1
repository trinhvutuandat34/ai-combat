# V24 candidate (V23 branch + post-merge aim -1,000 for 3 s / 5 s) HELD-OUT VALIDATION, paired vs ApexV23's branch:
# fresh bf_val3lad (108) and the held-out strong-like split strong_val (8), both on bf_val3_6.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "my_agents/_sweep/r4/bfc_oc_lo_hs.yaml", "my_agents/_sweep/evo/v24c_pm1000_3.yaml", "my_agents/_sweep/evo/v24c_pm1000_5.yaml"
& $py lab/league.py --out lab/results/bf_val3.jsonl --opps lab/archetypes/bf_val3lad.txt --seeds lab/seeds/bf_val3_6.txt --scenario butterfly --workers 8 @c *> lab/results/v24c_val3.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/bf_val3.jsonl --opps lab/archetypes/strong_val.txt --seeds lab/seeds/bf_val3_6.txt --scenario butterfly --workers 8 @c *> lab/results/v24c_sval.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/v24c_val.done
$labLock.ReleaseMutex()
