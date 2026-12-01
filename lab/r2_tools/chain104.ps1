# R3 butterfly screen 1 (lab/R3_BF_PLAN.md C1 head-on precision + r3_ap / r3_oc0 carry-overs): candidates vs
# lab/archetypes/bf_scr.txt (bf_dev 36 + r3_base 117) x lab/seeds/bf_dev6.txt, sides alternating by seed.
# ApexV20 base rows: chain103 (r3_base, both sides) + the bf_dev cells added here.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/league.py --out lab/results/bf_dev.jsonl --opps lab/archetypes/bf_scr.txt --seeds lab/seeds/bf_dev6.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/bf_hs150.yaml" "$s/bf_hsap150.yaml" "$s/bf_g150.yaml" "$s/bf_e60hg.yaml" "$s/r3_ap.yaml" "$s/r3_oc0.yaml" *> lab/results/bf_scr1.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_scr1.done
