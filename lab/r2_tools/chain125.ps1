# R3: V23 branch + ONLY the adaptive high-foe turn-in (ad_high 0 / -500) - validation paired vs bfc_oc_lo_hs on bf_val2lad x
# bf_val2_6 (-> bf_val2.jsonl). Runs after the evolution loop stops (STOP set 10-24 16:15).
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/league.py --out lab/results/bf_val2.jsonl --opps lab/archetypes/bf_val2lad.txt --seeds lab/seeds/bf_val2_6.txt --scenario butterfly --workers 8 my_agents/_sweep/r4/bfc_oc_lo_hs.yaml my_agents/_sweep/r4/v23_adh0.yaml my_agents/_sweep/r4/v23_adhm500.yaml *> lab/results/bf_val2_adh.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_val2_adh.done
