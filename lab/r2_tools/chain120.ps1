# R3 butterfly LOOP cycle 5 (after ApexV23): candidates gen_bfc5 vs the funnel and the HARD ladder (bf_hard5), base = bfc_oc_lo_hs
# (= ApexV23's butterfly branch). Runs after chain118.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_fun.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 "$s/c5_oclead.yaml" "$s/c5_fk350.yaml" "$s/c5_fk340.yaml" "$s/c5_amlead.yaml" "$s/c5_core_lohs.yaml" "$s/c5_coredef_lohs.yaml" *> lab/results/bf_c5.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_c5.done
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_hard5.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 "$s/bfc_oc_lo_hs.yaml" "$s/c5_oclead.yaml" "$s/c5_fk350.yaml" "$s/c5_fk340.yaml" "$s/c5_amlead.yaml" "$s/c5_core_lohs.yaml" "$s/c5_coredef_lohs.yaml" *> lab/results/bf_c5hard.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_c5hard.done
