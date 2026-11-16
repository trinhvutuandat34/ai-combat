# V22 screen 1+2 remainder (lab/V22_PLAN.md 4), one league call so the 8 workers never idle between candidates:
# x_pab60 (max-thrust press vs a >= 60 kt faster foe), x_noab (no fast-closure abort), x_bn90 (break held to 90 deg),
# x_cdfe (dive-extend only vs fast closers) vs rf_dev x perch_screen10, defense side. Dropped after partial results:
# x_brd/x_brd0 (afterburner break, +9/-17 at 206 cells), x_nab_dfe, x_bn60, x_pab100, x_cdfe25 (time).
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/league.py --fast --out lab/results/v22_scr1.jsonl --opps lab/archetypes/rf_dev.txt --seeds lab/seeds/perch_screen10.txt --scenario perch_offense --side red --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/x_pab60.yaml" "$s/x_noab.yaml" "$s/x_bn90.yaml" "$s/x_cdfe.yaml" *> lab/results/v22_scr89.log
