# V22 screen 1+2 aim curve (lab/V22_PLAN.md 4), one league call so the 8 workers never idle between candidates:
# extension aim curve around x_dfe0: x_dfe5 (+500), x_dfem5 (-500) vs rf_dev x perch_screen10.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/league.py --fast --out lab/results/v22_scr1.jsonl --opps lab/archetypes/rf_dev.txt --seeds lab/seeds/perch_screen10.txt --scenario perch_offense --side red --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/x_dfe5.yaml" "$s/x_dfem5.yaml" *> lab/results/v22_scr91.log
