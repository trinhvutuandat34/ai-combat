# V22 screen 3 (lab/V22_PLAN.md 4): extension aim changed ONLY vs an afterburner attacker (foe > ~470 KCAS):
# x_abx0 (aim 0) / x_abx15 (aim -1,500) vs the afterburner half of rf_dev (rf_dev_ab, 24 trees) x perch_screen10,
# defense side; press games are identical by construction (checked on a press subset afterwards).
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/league.py --fast --out lab/results/v22_scr1.jsonl --opps lab/archetypes/rf_dev_ab.txt --seeds lab/seeds/perch_screen10.txt --scenario perch_offense --side red --workers 8 my_agents/SUBMIT_apex_v20.yaml "$s/x_abx0.yaml" "$s/x_abx15.yaml" *> lab/results/v22_scr92.log
