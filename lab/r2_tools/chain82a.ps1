# Release-gate BASE rows (lab/V20_PLAN.md 11.2 step 3): ApexV20 (ecd20) on FINAL8 (r2final8 x final8_20, both roles) and
# the tight validation family (rltt_val x final8_20, both roles). Base only - no candidate is run or looked at here.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")   # one chain writes lab/results at a time
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }   # a killed holder still hands it over
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"
& $py lab/league.py --fast --out lab/results/r2_final8.jsonl --opps lab/archetypes/r2final8.txt --seeds lab/seeds/final8_20.txt --scenario perch_offense --both --workers 4 "$s/ecd20.yaml" *> lab/results/r2_final8_82a.log; Step "final8 base"
& $py lab/league.py --fast --out lab/results/r2_rlttval.jsonl --opps lab/archetypes/rltt_val.txt --seeds lab/seeds/final8_20.txt --scenario perch_offense --both --workers 4 "$s/ecd20.yaml" *> lab/results/r2_rlttval82a.log; Step "rltt_val base"
