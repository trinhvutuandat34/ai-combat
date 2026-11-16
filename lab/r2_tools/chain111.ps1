# R3 butterfly loop, cycle 2 queue (replaces chain110; league.py skips finished games):
# (1) screen 5 gen_bf5 on the funnel; (2) STAGE 2 of the cycle-1 leader bfc_oc_lo_hs on bf_scr x bf_dev6;
# (3) cycle-2 neighbourhood gen_bfc2 on the funnel; (4) contenders vs adv_dev + self pool (bf_new2);
# (5) lean trees gen_bf6 on the funnel.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_fun.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/bf_am_ap0.yaml" "$s/bf_am_noap.yaml" "$s/bf_am_hs.yaml" *> lab/results/bf_s5.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_s5.done
& $py lab/league.py --out lab/results/bf_dev.jsonl --opps lab/archetypes/bf_scr.txt --seeds lab/seeds/bf_dev6.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/bfc_oc_lo_hs.yaml" *> lab/results/bf_st2a.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_st2a.done
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_fun.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/c2_ti1000.yaml" "$s/c2_ti2000.yaml" "$s/c2_ti2500.yaml" "$s/c2_rng4k.yaml" "$s/c2_rng8k.yaml" "$s/c2_h140.yaml" "$s/c2_h160.yaml" "$s/c2_nooc.yaml" "$s/c2_nold.yaml" "$s/c2_ipa.yaml" *> lab/results/bf_c2.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_c2.done
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_new2.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/bfc_oc_lo_hs.yaml" "$s/bfc_oc_ab.yaml" "$s/bfc_oc_ipa.yaml" "$s/bf_oc0_nold.yaml" "$s/c2_ti1000.yaml" "$s/c2_ti2000.yaml" "$s/c2_ti2500.yaml" "$s/c2_rng4k.yaml" "$s/c2_rng8k.yaml" "$s/c2_h140.yaml" "$s/c2_h160.yaml" "$s/c2_nooc.yaml" "$s/c2_nold.yaml" "$s/c2_ipa.yaml" *> lab/results/bf_new2.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_new2.done
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_fun.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/bf_core.yaml" "$s/bf_core_def.yaml" "$s/bf_core_do.yaml" "$s/bf_lean_v20.yaml" *> lab/results/bf_s6.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_s6.done
