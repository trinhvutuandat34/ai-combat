# SDK v3.11.0 (engine 67541ccf: back_to_back + extend cap 60 s) regression vs v3.10.0 (env e109b2e5eb04b8fc), then the
# first R4 back_to_back baseline: ApexV23 (butterfly latch fires at ATA 139) vs ApexV20 on bf_fun x b2b_dev4 both sides.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/league.py --fast --out lab/results/regr_v3110_bf.jsonl --opps lab/archetypes/bf_fun.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v23.yaml *> lab/results/regr_v3110_bf.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --fast --out lab/results/b2b_dev.jsonl --opps lab/archetypes/bf_fun.txt --seeds lab/seeds/b2b_dev4.txt --scenario back_to_back --both --workers 8 my_agents/SUBMIT_apex_v23.yaml my_agents/SUBMIT_apex_v20.yaml *> lab/results/b2b_dev.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/b2b_dev.done
& $py lab/league.py --fast --out lab/results/regr_v3110_neutral.jsonl --opps lab/archetypes/perch.txt --seeds lab/seeds/perch_screen10.txt --scenario neutral_duel --both --workers 8 my_agents/_sweep/r4/ecd20.yaml *> lab/results/regr_v3110_neutral.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --fast --out lab/results/regr_v3110_perch.jsonl --opps lab/archetypes/rf_dev.txt --seeds lab/seeds/r2real4.txt --scenario perch_offense --side red --workers 8 my_agents/SUBMIT_apex_v20.yaml *> lab/results/regr_v3110_perch.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/r2_tools/battery.py my_agents/_sweep/r4/ecd20.yaml b340d_ecd20_v3110 --workers 8 *> lab/results/b340d_ecd20_v3110.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/regr_v3110.done
