# R3 butterfly loop queue (replaces chain111 tail + chain114; league.py skips finished games):
# (1) contenders vs adv_dev + self (bf_new2); (2) VALIDATION of the leader bfc_oc_lo_hs (bf_vlad x bf_val6 -> bf_val.jsonl);
# (3) cycle-3 pass-2 + turn-in range candidates on the funnel; (4) contenders vs leader mutants (bf_new3);
# (5) cycle 3 vs bf_new2; (6) lean trees on the funnel.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_new2.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/bfc_oc_lo_hs.yaml" "$s/bfc_oc_ab.yaml" "$s/bfc_oc_ipa.yaml" "$s/bf_oc0_nold.yaml" "$s/c2_ti1000.yaml" "$s/c2_ti2000.yaml" "$s/c2_ti2500.yaml" "$s/c2_rng4k.yaml" "$s/c2_rng8k.yaml" "$s/c2_h140.yaml" "$s/c2_h160.yaml" "$s/c2_nooc.yaml" "$s/c2_nold.yaml" "$s/c2_ipa.yaml" *> lab/results/bf_new2.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_new2.done
& $py lab/league.py --out lab/results/bf_val.jsonl --opps lab/archetypes/bf_vlad.txt --seeds lab/seeds/bf_val6.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/bfc_oc_lo_hs.yaml" *> lab/results/bfval_bfc_oc_lo_hs.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bfval_bfc_oc_lo_hs.done
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_fun.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/c3_r8k.yaml" "$s/c3_r9k.yaml" "$s/c3_r11k.yaml" "$s/c3_r9k_h140.yaml" "$s/c3_r9k_g.yaml" "$s/c3_ti5k.yaml" "$s/c3_ti7k.yaml" *> lab/results/bf_c3.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_c3.done
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_new3.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/bfc_oc_lo_hs.yaml" "$s/bfc_oc_ab.yaml" "$s/bfc_oc_ipa.yaml" "$s/bf_oc0_nold.yaml" "$s/c2_h140.yaml" "$s/c3_r8k.yaml" "$s/c3_r9k.yaml" "$s/c3_r11k.yaml" "$s/c3_r9k_h140.yaml" "$s/c3_r9k_g.yaml" "$s/c3_ti5k.yaml" "$s/c3_ti7k.yaml" *> lab/results/bf_new3.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_new3.done
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_new2.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/c3_r8k.yaml" "$s/c3_r9k.yaml" "$s/c3_r11k.yaml" "$s/c3_r9k_h140.yaml" "$s/c3_r9k_g.yaml" "$s/c3_ti5k.yaml" "$s/c3_ti7k.yaml" *> lab/results/bf_new2c3.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_new2c3.done
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_fun.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/bf_core.yaml" "$s/bf_core_def.yaml" "$s/bf_core_do.yaml" "$s/bf_lean_v20.yaml" *> lab/results/bf_s6.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_s6.done
