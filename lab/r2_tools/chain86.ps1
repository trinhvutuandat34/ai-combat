# V22 defense screen 1 (lab/V22_PLAN.md): ApexV20 + single-change candidates (x_dfe15, x_dfe0 done first; x_nab_dfe dropped after x_dfe15 lost press -8 %) defending vs the real-field family
# rf_dev (36 trees, all styles) x perch_screen10. Waits for the rf calibration run (PID -after) first.
param([int]$after = 0)
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
if ($after) { while (Get-Process -Id $after -ErrorAction SilentlyContinue) { Start-Sleep 20 } }
& $py lab/league.py --fast --out lab/results/v22_scr1.jsonl --opps lab/archetypes/rf_dev.txt --seeds lab/seeds/perch_screen10.txt --scenario perch_offense --side red --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/x_noab.yaml" "$s/x_bn90.yaml" "$s/x_bn60.yaml" *> lab/results/v22_scr1.log
