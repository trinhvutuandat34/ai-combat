# V22 defense screen 2 (lab/V22_PLAN.md): energy in the defensive fight - x_brd / x_brd0 / x_pab60 / x_pab100 vs
# rf_dev x perch_screen10, defense side. Same results file as screen 1 (ApexV20 base rows are reused).
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/league.py --fast --out lab/results/v22_scr1.jsonl --opps lab/archetypes/rf_dev.txt --seeds lab/seeds/perch_screen10.txt --scenario perch_offense --side red --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/x_brd.yaml" "$s/x_brd0.yaml" "$s/x_pab60.yaml" "$s/x_pab100.yaml" *> lab/results/v22_scr2.log
