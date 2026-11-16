# R3 validation (provisional rule, lab/R3_PLAN.md): screen-A winners r3_p1hs (stable straight head-on approach for
# t < 60 s) and r3_hs (whole game) vs ApexV20 on the R3 validation ladder (89 trees, never screened on) x r3_val4
# (fresh seeds), both sides, under the time-varying cone.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
$env:AICOMBAT_WEZ_SCHEDULE = "60:5,150:10,300:15"
& $py lab/league.py --fast --out lab/results/r3o_val.jsonl --opps lab/archetypes/r3_val.txt --seeds lab/seeds/r3_val4.txt --scenario neutral_duel --both --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/r3_p1hs.yaml" "$s/r3_hs.yaml" *> lab/results/r3_val.log
