# R3 baseline under the OFFICIAL round-3 cone (organiser notice 2026-10-14: ATA < 5 deg 0-60 s, < 10 deg 60-150 s,
# < 15 deg 150-300 s; lab/wezsched.py): ApexV20 vs lab/archetypes/r3_base.txt (120 trees) x the 4 real R1 seeds, both
# sides. Queued behind the SDK v3.9.1 regression (chain98) by the lab mutex.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$env:AICOMBAT_WEZ_SCHEDULE = "60:5,150:10,300:15"
& $py lab/league.py --fast --out lab/results/r3o_dev.jsonl --opps lab/archetypes/r3_base.txt --seeds lab/seeds/r3_scr4.txt --scenario neutral_duel --both --workers 8 my_agents/SUBMIT_apex_v20.yaml *> lab/results/r3o_base.log
"done" | Out-File lab/results/r3o_base.done
