# R3 butterfly baseline: ApexV20 vs lab/archetypes/r3_base.txt (117 trees) x lab/seeds/bf_dev6.txt, both sides
# (also checks the rulebook's mirror symmetry per seed). Engine timed WEZ (v3.10.0), no lab cone hook.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/league.py --out lab/results/bf_dev.jsonl --opps lab/archetypes/r3_base.txt --seeds lab/seeds/bf_dev6.txt --scenario butterfly --both --workers 8 my_agents/SUBMIT_apex_v20.yaml *> lab/results/bf_base.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_base.done
