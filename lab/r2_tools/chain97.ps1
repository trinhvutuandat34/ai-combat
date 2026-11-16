# R3 screen B (provisional rule, lab/R3_PLAN.md): r3_p1oc / r3_p1ld / r3_p12hs (add-ons to r3_p1hs) vs the R3 screen
# ladder (89 trees) x r3_scr4, both sides, under the time-varying cone. Base + r3_p1hs rows exist (screen A).
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
$env:AICOMBAT_WEZ_SCHEDULE = "60:5,150:10,300:15"
& $py lab/league.py --fast --out lab/results/r3o_dev.jsonl --opps lab/archetypes/r3_scr.txt --seeds lab/seeds/r3_scr4.txt --scenario neutral_duel --both --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/r3_p1hs.yaml" "$s/r3_p1oc.yaml" "$s/r3_p1ld.yaml" "$s/r3_p12hs.yaml" *> lab/results/r3_scrB.log
