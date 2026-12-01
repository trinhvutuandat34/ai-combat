# SDK v3.10.0 (engine b1928d4c) regression vs v3.9.1 (engine 3a06796, env 9a68957372b596a9): same games, compare tag /
# HP / end time. Battery (80), neutral_duel 620 (ecd20 = ApexV20 tree), perch defense calib (144).
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
& $py lab/r2_tools/battery.py my_agents/_sweep/r4/ecd20.yaml b340d_ecd20_v3100 --workers 8 *> lab/results/b340d_ecd20_v3100.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --fast --out lab/results/regr_v3100_neutral.jsonl --opps lab/archetypes/perch.txt --seeds lab/seeds/perch_screen10.txt --scenario neutral_duel --both --workers 8 my_agents/_sweep/r4/ecd20.yaml *> lab/results/regr_v3100_neutral.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --fast --out lab/results/regr_v3100_perch.jsonl --opps lab/archetypes/rf_dev.txt --seeds lab/seeds/r2real4.txt --scenario perch_offense --side red --workers 8 my_agents/SUBMIT_apex_v20.yaml *> lab/results/regr_v3100_perch.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/regr_v3100.done
