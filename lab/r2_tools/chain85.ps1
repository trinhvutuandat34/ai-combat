# Section-12 eligibility + release gate for ONE bait candidate (lab/V20_PLAN.md 12, steps 1-3). The bugoutX8 count
# (step 1, >= 5 of 44 converted) is checked by hand before this chain is launched. Stops at the first failed condition.
# The FINAL9 candidate run waits for the ApexV20 base run (PID -basepid) that appends to the same results file, and for
# lab/results/go_<cand>.txt, written by hand only after the screens name this candidate the winner (one candidate on FINAL9).
param([Parameter(Mandatory = $true)][string]$cand, [Parameter(Mandatory = $true)][int]$basepid)
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")   # one chain writes lab/results at a time
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
$log = "lab/results/chain85_$cand.log"
function Step($label) { if ($LASTEXITCODE -ne 0) { "STOP: $label failed (exit $LASTEXITCODE)" | Out-File -Append $log; exit 1 } else { "ok: $label" | Out-File -Append $log } }
# no `mk_r4.py --all` here: two concurrent runs race on os.replace (it failed once, 22:21); the screens built the file
if (-not (Test-Path "$s/$cand.yaml")) { "STOP: $s/$cand.yaml missing" | Out-File -Append $log; exit 1 }
& $py lab/r2_tools/battery.py "$s/$cand.yaml" "b340d_$cand" --workers 8 *> "lab/results/b340d_$cand.log"; Step "battery run"
& $py lab/r2_tools/battcheck.py $cand *>> $log; Step "battcheck (>= 117, no ApexV20 win lost)"
& $py lab/league.py --fast --out lab/results/r2_final6.jsonl --cells lab/cells/r2s6.txt --workers 8 "$s/$cand.yaml" *> "lab/results/r2_r2s6_85_$cand.log"; Step "r2s6 run"
& $py lab/r2_tools/zoocheck.py $cand --base ecd20 --min 0.0 *>> $log; Step "FINAL6 d pts/pair >= 0"
& $py lab/league.py --fast --out lab/results/r2_rlfam.jsonl --opps lab/archetypes/rlfam_dev.txt --seeds lab/seeds/perch_dev20.txt --scenario perch_offense --both --workers 8 "$s/$cand.yaml" *> "lab/results/r2_rlfam85_$cand.log"; Step "rlfam run"
& $py lab/r2_tools/pcheck.py lab/results/r2_rlfam.jsonl lab/archetypes/rlfam_dev.txt lab/seeds/perch_dev20.txt $cand --min -0.02 *>> $log; Step "RL family d pts/pair >= -0.02"
"ELIGIBLE - waiting for lab/results/go_$cand.txt (written only once this candidate is the section-12 winner)" | Out-File -Append $log
while (-not (Test-Path "lab/results/go_$cand.txt")) { Start-Sleep 30 }
while (Get-Process -Id $basepid -ErrorAction SilentlyContinue) { Start-Sleep 30 }
& $py lab/r2_tools/gatecheck.py --base-only --final9 *>> $log; Step "FINAL9 + neutral base rows complete"
& $py lab/league.py --fast --out lab/results/r2_final9.jsonl --opps lab/archetypes/r2final9.txt --seeds lab/seeds/final9_20.txt --scenario perch_offense --both --workers 8 "$s/$cand.yaml" *> "lab/results/r2_final9_85_$cand.log"; Step "FINAL9 run"
& $py lab/league.py --fast --out lab/results/r2_neutral.jsonl --opps lab/archetypes/perch.txt --seeds lab/seeds/perch_screen10.txt --scenario neutral_duel --both --workers 8 "$s/$cand.yaml" *> "lab/results/r2_neu85_$cand.log"; Step "neutral run"
& $py lab/r2_tools/gatecheck.py $cand --final9 *>> $log
if ($LASTEXITCODE -eq 0) { "VERDICT: GATE PASS" | Out-File -Append $log } else { "VERDICT: GATE FAIL" | Out-File -Append $log }
