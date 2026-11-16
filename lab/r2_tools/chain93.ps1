# R3 baseline (provisional rule, lab/R3_PLAN.md): ApexV20 in neutral_duel vs the R3 dev ladder (88 trees) x r3_dev6,
# both sides - first under the time-varying cone (lab/wezsched.py), then under the standard engine for comparison.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$env:AICOMBAT_WEZ_SCHEDULE = "60:5,150:10,300:15"
& $py lab/league.py --fast --out lab/results/r3o_dev.jsonl --opps lab/archetypes/r3_dev.txt --seeds lab/seeds/r3_dev6.txt --scenario neutral_duel --both --workers 8 my_agents/SUBMIT_apex_v20.yaml *> lab/results/r3_dev_base.log
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE
& $py lab/league.py --fast --out lab/results/r3o_dev_std.jsonl --opps lab/archetypes/r3_dev.txt --seeds lab/seeds/r3_dev6.txt --scenario neutral_duel --both --workers 8 my_agents/SUBMIT_apex_v20.yaml *> lab/results/r3_dev_std.log
