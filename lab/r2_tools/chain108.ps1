# R3 butterfly COMBOS (mk_r4.gen_bfc1) + pass-2 turn-around screen (mk_r4.gen_bf4) on the funnel (bf_fun x bf_fun4, sides alternating), THEN random search stage 1
# (chain107's command: mk_r4.gen_bfrs, 32 configs x bf_fun2a) - one script so the order is fixed.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_fun.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/bfc_oc_lo.yaml" "$s/bfc_oc_lo750.yaml" "$s/bfc_oc_ab.yaml" "$s/bfc_oc_ablo.yaml" "$s/bfc_oc_hs.yaml" "$s/bfc_oc_lo_hs.yaml" "$s/bfc_oc_ab_hs.yaml" "$s/bfc_oc_ipa.yaml" "$s/bf_oc_m1000.yaml" "$s/bf_oc_m2000.yaml" "$s/bf_oc_lead1.yaml" "$s/bf_oc0_nold.yaml" "$s/bf_oc0_ab.yaml" *> lab/results/bf_c1.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_c1.done
& $py lab/league.py --fast --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_fun.txt --seeds lab/seeds/bf_fun2a.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/bfr00.yaml" "$s/bfr01.yaml" "$s/bfr02.yaml" "$s/bfr03.yaml" "$s/bfr04.yaml" "$s/bfr05.yaml" "$s/bfr06.yaml" "$s/bfr07.yaml" "$s/bfr08.yaml" "$s/bfr09.yaml" "$s/bfr10.yaml" "$s/bfr11.yaml" "$s/bfr12.yaml" "$s/bfr13.yaml" "$s/bfr14.yaml" "$s/bfr15.yaml" "$s/bfr16.yaml" "$s/bfr17.yaml" "$s/bfr18.yaml" "$s/bfr19.yaml" "$s/bfr20.yaml" "$s/bfr21.yaml" "$s/bfr22.yaml" "$s/bfr23.yaml" "$s/bfr24.yaml" "$s/bfr25.yaml" "$s/bfr26.yaml" "$s/bfr27.yaml" "$s/bfr28.yaml" "$s/bfr29.yaml" "$s/bfr30.yaml" "$s/bfr31.yaml" *> lab/results/bf_rs1.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_rs1.done
