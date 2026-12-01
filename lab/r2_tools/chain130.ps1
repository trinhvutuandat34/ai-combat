# conditional post-merge screen: pmc100/200 x 3/5 s + unconditional v24c_pm1000_3 + V23 branch on pmc_scr x bf_fun4.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "my_agents/_sweep/r4/bfc_oc_lo_hs.yaml", "my_agents/_sweep/evo/v24c_pm1000_3.yaml", "my_agents/_sweep/evo/pmc100_3.yaml", "my_agents/_sweep/evo/pmc100_5.yaml", "my_agents/_sweep/evo/pmc200_3.yaml", "my_agents/_sweep/evo/pmc200_5.yaml"
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/pmc_scr.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 @c *> lab/results/pmc_scr.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/pmc_scr.done
$labLock.ReleaseMutex()
