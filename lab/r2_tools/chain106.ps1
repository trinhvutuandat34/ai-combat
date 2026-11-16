# R3 butterfly FUNNEL screen (lab/R3_BF_PLAN.md screen 3: kill speed / energy (rd_gun lead, energy floor, no climb chase)):
# candidates vs lab/archetypes/bf_fun.txt (76, chosen by group) x lab/seeds/bf_fun4.txt, sides alternating.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_fun.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/bf_rdg0.yaml" "$s/bf_rdg05.yaml" "$s/bf_ef260.yaml" "$s/bf_ef300.yaml" "$s/bf_nc2000.yaml" *> lab/results/bf_fun3.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_fun3.done
