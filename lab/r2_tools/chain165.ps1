# R4 loop cycles 12/13 (lab/R4_PLAN.md, 11-06): fresh evolved pool tt_hard3 (pick_hard k 24 of mix5 vs c7_r4nlf8)
#   x dev4c_eval --both (seeds unseen by the pick), leader + all cycle-12/13 candidates
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "c7_r4nlf8", "c12_s45", "c12_s45a150", "c12_s45a150g6", "c13_ds", "c13_s45ds" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
& $py lab/league.py --out lab/results/tt_hard3.jsonl --opps lab/archetypes/tt_hard3.txt --seeds lab/_chk/dev4c_eval.txt --both --scenario back_to_back --workers 8 @c *> lab/results/r4c12_hard3.log
"exit $LASTEXITCODE" | Out-File lab/results/r4c12_hard3.done
