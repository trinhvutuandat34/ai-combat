# R3 butterfly loop, cycle 1 queue (replaces chain109; league.py skips finished games):
# (1) combos gen_bfc1 + gen_bf4 and (2) screen 5 gen_bf5 and (3) lean trees gen_bf6 on the funnel (bf_fun x bf_fun4);
# (4) every candidate so far on the cycle-1 NEW opponents (adv_dev + bf_self) -> full bf_train rows;
# (5) random search gen_bfrs on bf_train x bf_fun2a (fast).
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_fun.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/bfc_oc_lo.yaml" "$s/bfc_oc_lo750.yaml" "$s/bfc_oc_ab.yaml" "$s/bfc_oc_ablo.yaml" "$s/bfc_oc_hs.yaml" "$s/bfc_oc_lo_hs.yaml" "$s/bfc_oc_ab_hs.yaml" "$s/bfc_oc_ipa.yaml" "$s/bf_oc_m1000.yaml" "$s/bf_oc_m2000.yaml" "$s/bf_oc_lead1.yaml" "$s/bf_oc0_nold.yaml" "$s/bf_oc0_ab.yaml" *> lab/results/bf_c1.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_c1.done
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_fun.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/bf_am_ap0.yaml" "$s/bf_am_noap.yaml" "$s/bf_am_hs.yaml" *> lab/results/bf_s5.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_s5.done
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_fun.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/bf_core.yaml" "$s/bf_core_def.yaml" "$s/bf_core_do.yaml" "$s/bf_lean_v20.yaml" *> lab/results/bf_s6.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_s6.done
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_new1.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/bf_hs150.yaml" "$s/bf_t_ab.yaml" "$s/bf_t_lo.yaml" "$s/r3_oc0.yaml" "$s/bf_d_ipa150.yaml" "$s/bfc_oc_lo.yaml" "$s/bfc_oc_lo750.yaml" "$s/bfc_oc_ab.yaml" "$s/bfc_oc_ablo.yaml" "$s/bfc_oc_hs.yaml" "$s/bfc_oc_lo_hs.yaml" "$s/bfc_oc_ab_hs.yaml" "$s/bfc_oc_ipa.yaml" "$s/bf_oc_m1000.yaml" "$s/bf_oc_m2000.yaml" "$s/bf_oc_lead1.yaml" "$s/bf_oc0_nold.yaml" "$s/bf_oc0_ab.yaml" "$s/bf_am_ap0.yaml" "$s/bf_am_noap.yaml" "$s/bf_am_hs.yaml" "$s/bf_core.yaml" "$s/bf_core_def.yaml" "$s/bf_core_do.yaml" "$s/bf_lean_v20.yaml" *> lab/results/bf_new1.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_new1.done
& $py lab/league.py --fast --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_train.txt --seeds lab/seeds/bf_fun2a.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/bfr00.yaml" "$s/bfr01.yaml" "$s/bfr02.yaml" "$s/bfr03.yaml" "$s/bfr04.yaml" "$s/bfr05.yaml" "$s/bfr06.yaml" "$s/bfr07.yaml" "$s/bfr08.yaml" "$s/bfr09.yaml" "$s/bfr10.yaml" "$s/bfr11.yaml" "$s/bfr12.yaml" "$s/bfr13.yaml" "$s/bfr14.yaml" "$s/bfr15.yaml" "$s/bfr16.yaml" "$s/bfr17.yaml" "$s/bfr18.yaml" "$s/bfr19.yaml" "$s/bfr20.yaml" "$s/bfr21.yaml" "$s/bfr22.yaml" "$s/bfr23.yaml" "$s/bfr24.yaml" "$s/bfr25.yaml" "$s/bfr26.yaml" "$s/bfr27.yaml" "$s/bfr28.yaml" "$s/bfr29.yaml" "$s/bfr30.yaml" "$s/bfr31.yaml" *> lab/results/bf_rs1.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_rs1.done
