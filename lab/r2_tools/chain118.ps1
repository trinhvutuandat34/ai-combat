# R3 release IDENTITY checks for v23 (= butterfly-gated bfc_oc_lo_hs; replaces chain117 tail): v23 must replay
# (1) ApexV20/ecd20 on neutral_duel 620, (2) ApexV20 on the battery, (3) bfc_oc_lo_hs on the funnel and (4) on the
# 1,416 gate cells, game for game. Then (5) tie variants vs leader mutants and (6) lean trees.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/league.py --fast --out lab/results/regr_v3100_neutral.jsonl --opps lab/archetypes/perch.txt --seeds lab/seeds/perch_screen10.txt --scenario neutral_duel --both --workers 8 "$s/v23.yaml" *> lab/results/v23_nd.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/r2_tools/battery.py "$s/v23.yaml" b340d_v23 --workers 8 *> lab/results/b340d_v23.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_fun.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 "$s/v23.yaml" *> lab/results/v23_fun.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/bf_gate.jsonl --opps lab/archetypes/bf_gate.txt --seeds lab/seeds/bf_test8.txt --scenario butterfly --workers 8 "$s/v23.yaml" *> lab/results/v23_gate.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/v23_identity.done
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_new3.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/bfc_oc_lo_hs.yaml" "$s/c2_h140.yaml" "$s/c3_r9k_h140.yaml" "$s/c4_once_h140.yaml" *> lab/results/bf_new3.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_new3.done
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_fun.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/bf_core.yaml" "$s/bf_core_def.yaml" "$s/bf_core_do.yaml" "$s/bf_lean_v20.yaml" *> lab/results/bf_s6.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_s6.done
