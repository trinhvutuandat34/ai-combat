# V22 validation (lab/V22_PLAN.md 4): ApexV20 + candidate(s) vs rf_val x v22_val10, BOTH roles, then rltt_val
# defense. Data never used for screening. Usage: chain88.ps1 -cands x_a,x_b
param([Parameter(Mandatory = $true)][string[]]$cands)
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$files = @("my_agents/SUBMIT_apex_v20.yaml") + ($cands | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" })
& $py lab/league.py --fast --out lab/results/v22_val.jsonl --opps lab/archetypes/rf_val.txt --seeds lab/seeds/v22_val10.txt --scenario perch_offense --both --workers 8 @files *> lab/results/v22_val.log
& $py lab/league.py --fast --out lab/results/v22_val_rltt.jsonl --opps lab/archetypes/rltt_val.txt --seeds lab/seeds/v22_val10.txt --scenario perch_offense --side red --workers 8 @files *> lab/results/v22_val_rltt.log
