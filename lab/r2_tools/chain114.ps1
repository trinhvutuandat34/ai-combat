# R3 butterfly loop (replaces chain113, runs after chain111): (1) cycle-3 pass-2 candidates gen_bfc3 on the funnel;
# (2) contenders incl. cycle 2/3 vs the leader-mutant pool mut1_dev (bf_new3) and adv_dev + self (bf_new2) for c3.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_fun.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/c3_r8k.yaml" "$s/c3_r9k.yaml" "$s/c3_r11k.yaml" "$s/c3_r9k_h140.yaml" "$s/c3_r9k_g.yaml" *> lab/results/bf_c3.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_c3.done
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_new3.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/bfc_oc_lo_hs.yaml" "$s/bfc_oc_ab.yaml" "$s/bfc_oc_ipa.yaml" "$s/bf_oc0_nold.yaml" "$s/c2_ti1000.yaml" "$s/c2_ti2000.yaml" "$s/c2_ti2500.yaml" "$s/c2_rng4k.yaml" "$s/c2_rng8k.yaml" "$s/c2_h140.yaml" "$s/c2_h160.yaml" "$s/c2_nooc.yaml" "$s/c2_nold.yaml" "$s/c2_ipa.yaml" "$s/c3_r8k.yaml" "$s/c3_r9k.yaml" "$s/c3_r11k.yaml" "$s/c3_r9k_h140.yaml" "$s/c3_r9k_g.yaml" *> lab/results/bf_new3.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_new3.done
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_new2.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/c3_r8k.yaml" "$s/c3_r9k.yaml" "$s/c3_r11k.yaml" "$s/c3_r9k_h140.yaml" "$s/c3_r9k_g.yaml" *> lab/results/bf_new2c3.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_new2c3.done
