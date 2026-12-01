# R4 loop cycle 11 (lab/R4_PLAN.md, 11-06): adversary evolution on a mixed pool. Leader c7_r4nlf8 vs mix5
#   (tt_evo5 + b2b_evo1 + self-play checkpoints) x dev4c_pick --both; pick_hard then scores the hardest on dev4c_eval.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/league.py --out lab/results/mix5_pick.jsonl --opps lab/archetypes/mix5.txt --seeds lab/_chk/dev4c_pick.txt --scenario back_to_back --workers 8 --both my_agents/_sweep/r4/c7_r4nlf8.yaml *> lab/results/r4c11_pick.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c11_pick.done
