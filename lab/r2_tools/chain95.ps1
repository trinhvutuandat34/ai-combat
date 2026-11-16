# R3 screen A (provisional rule, lab/R3_PLAN.md): head-on precision candidates vs the R3 screen ladder (rf_dev,
# unseen, strong lineage, R3-adapted; 89 trees) x the 4 real R1 seeds, both sides, under the time-varying cone.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
$env:AICOMBAT_WEZ_SCHEDULE = "60:5,150:10,300:15"
& $py lab/league.py --fast --out lab/results/r3o_dev.jsonl --opps lab/archetypes/r3_scr.txt --seeds lab/seeds/r3_scr4.txt --scenario neutral_duel --both --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/r3_hs.yaml" "$s/r3_p1hs.yaml" "$s/r3_p1hsg.yaml" "$s/r3_p1ap.yaml" *> lab/results/r3_scrA.log
