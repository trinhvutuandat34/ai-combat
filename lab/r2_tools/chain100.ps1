# R3 official-rule screen (lab/R3_PLAN.md): phase-agnostic candidates r3_hs, r3_ap, r3_hsap, r3_nold, r3_oc0 vs
# lab/archetypes/r3o_scr.txt (100 trees) x the 4 real R1 seeds, sides alternating by seed (league default), cone
# 60:5,150:10,300:15. ApexV20 rows exist for both sides (chain99 baseline).
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
$env:AICOMBAT_WEZ_SCHEDULE = "60:5,150:10,300:15"
& $py lab/league.py --fast --out lab/results/r3o_dev.jsonl --opps lab/archetypes/r3o_scr.txt --seeds lab/seeds/r3_scr4.txt --scenario neutral_duel --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/r3_hs.yaml" "$s/r3_ap.yaml" "$s/r3_hsap.yaml" "$s/r3_nold.yaml" "$s/r3_oc0.yaml" *> lab/results/r3o_scr.log
"done" | Out-File lab/results/r3o_scr.done
