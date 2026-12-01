# R3 butterfly FUNNEL screen (lab/R3_BF_PLAN.md C1 head-on precision, C2 turn-in + doctrine, r3 carry-overs):
# candidates vs lab/archetypes/bf_fun.txt (76, chosen by group) x lab/seeds/bf_fun4.txt, sides alternating.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_fun.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/bf_hs150.yaml" "$s/bf_hsap150.yaml" "$s/bf_g150.yaml" "$s/bf_e60hg.yaml" "$s/bf_t_ab.yaml" "$s/bf_t_lo.yaml" "$s/bf_t_hi.yaml" "$s/r3_ap.yaml" "$s/r3_oc0.yaml" "$s/bf_d_ipg8.yaml" "$s/bf_d_ipa150.yaml" "$s/bf_d_ipa90.yaml" "$s/bf_d_fk350.yaml" "$s/bf_d_lv500.yaml" "$s/bf_d_lv1000.yaml" "$s/bf_d_gmin15.yaml" "$s/bf_d_ata35.yaml" *> lab/results/bf_fun.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_fun.done
