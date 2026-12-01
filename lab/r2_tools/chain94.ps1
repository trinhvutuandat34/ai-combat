# R3 baseline, part 2 (provisional rule, lab/R3_PLAN.md): ApexV20 vs the 24 R3-adapted dev trees (precise / patient
# first 60 s) x r3_dev6, both sides, under the time-varying cone.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$env:AICOMBAT_WEZ_SCHEDULE = "60:5,150:10,300:15"
& $py lab/league.py --fast --out lab/results/r3o_dev.jsonl --opps lab/archetypes/r3f_dev_adapt.txt --seeds lab/seeds/r3_dev6.txt --scenario neutral_duel --both --workers 8 my_agents/SUBMIT_apex_v20.yaml *> lab/results/r3_dev_base_adapt.log
