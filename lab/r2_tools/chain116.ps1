# R3 butterfly loop queue (replaces chain115 tail; league.py skips finished games):
# (1) cycle 3 (pass-2 windows, turn-in range) and (2) cycle 4 (turn-in latched once, upward turn-around) on the funnel;
# (3) contenders vs leader mutants (bf_new3); (4) cycles 3/4 vs adv_dev + self (bf_new2); (5) lean trees.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_fun.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/c3_r8k.yaml" "$s/c3_r9k.yaml" "$s/c3_r11k.yaml" "$s/c3_r9k_h140.yaml" "$s/c3_r9k_g.yaml" "$s/c3_ti5k.yaml" "$s/c3_ti7k.yaml" *> lab/results/bf_c3.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_c3.done
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_fun.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/c4_once.yaml" "$s/c4_once_h140.yaml" "$s/c4_once_r9k.yaml" "$s/c4_once_nold.yaml" "$s/c4_up2k.yaml" "$s/c4_up3k.yaml" "$s/c4_up2k_ab.yaml" "$s/c4_up2k_a120.yaml" *> lab/results/bf_c4.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_c4.done
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_new3.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/bfc_oc_lo_hs.yaml" "$s/c2_h140.yaml" "$s/c2_nold.yaml" "$s/c3_r8k.yaml" "$s/c3_r9k.yaml" "$s/c3_r11k.yaml" "$s/c3_r9k_h140.yaml" "$s/c3_r9k_g.yaml" "$s/c3_ti5k.yaml" "$s/c3_ti7k.yaml" "$s/c4_once.yaml" "$s/c4_once_h140.yaml" "$s/c4_once_r9k.yaml" "$s/c4_once_nold.yaml" "$s/c4_up2k.yaml" "$s/c4_up3k.yaml" "$s/c4_up2k_ab.yaml" "$s/c4_up2k_a120.yaml" *> lab/results/bf_new3.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_new3.done
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_new2.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/c3_r8k.yaml" "$s/c3_r9k.yaml" "$s/c3_r11k.yaml" "$s/c3_r9k_h140.yaml" "$s/c3_r9k_g.yaml" "$s/c3_ti5k.yaml" "$s/c3_ti7k.yaml" "$s/c4_once.yaml" "$s/c4_once_h140.yaml" "$s/c4_once_r9k.yaml" "$s/c4_once_nold.yaml" "$s/c4_up2k.yaml" "$s/c4_up3k.yaml" "$s/c4_up2k_ab.yaml" "$s/c4_up2k_a120.yaml" *> lab/results/bf_new2c34.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_new2c34.done
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_fun.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/bf_core.yaml" "$s/bf_core_def.yaml" "$s/bf_core_do.yaml" "$s/bf_lean_v20.yaml" *> lab/results/bf_s6.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_s6.done
