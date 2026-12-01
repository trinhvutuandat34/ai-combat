# R3 official-rule screen 2 (lab/R3_PLAN.md): combos r3_c1 (oc0 + hsap), r3_c2 (oc0 + ap) vs r3o_scr (100 trees) x 4
# R1 seeds alternating sides. Then VALIDATION on data never screened: r3_val.txt (rf_val, R3-adapted val, unseen2,
# strong lineage) x r3_val4 (fresh seeds), alternating sides: ApexV20, r3_oc0, r3_c1, r3_c2.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
$env:AICOMBAT_WEZ_SCHEDULE = "60:5,150:10,300:15"
& $py lab/league.py --fast --out lab/results/r3o_dev.jsonl --opps lab/archetypes/r3o_scr.txt --seeds lab/seeds/r3_scr4.txt --scenario neutral_duel --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/r3_c1.yaml" "$s/r3_c2.yaml" *> lab/results/r3o_scr2.log
"screen2 done" | Out-File lab/results/r3o_scr2.done
& $py lab/league.py --fast --out lab/results/r3o_val.jsonl --opps lab/archetypes/r3_val.txt --seeds lab/seeds/r3_val4.txt --scenario neutral_duel --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/r3_oc0.yaml" "$s/r3_c1.yaml" "$s/r3_c2.yaml" *> lab/results/r3o_val.log
"val done" | Out-File lab/results/r3o_val.done
