# V22 defense screen 2b: conditional dive-extend x_cdfe / x_cdfe25 vs
# rf_dev x perch_screen10, defense side. Same results file as screen 1 (ApexV20 base rows are reused).
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/league.py --fast --out lab/results/v22_scr1.jsonl --opps lab/archetypes/rf_dev.txt --seeds lab/seeds/perch_screen10.txt --scenario perch_offense --side red --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/x_cdfe.yaml" "$s/x_cdfe25.yaml" *> lab/results/v22_scr2b.log
