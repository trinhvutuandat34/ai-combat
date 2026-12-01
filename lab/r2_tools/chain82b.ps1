# Release gate for the 11.4 break winner (lab/V20_PLAN.md 11.2 step 3 / 11.4): FINAL6 eligibility check, then the unused
# reserve sets - FINAL8 (r2final8 x final8_20, both roles), tight validation family (rltt_val x final8_20, both roles)
# and the neutral_duel 620 guard. Base rows (ecd20) come from chain82a and earlier runs. The reserve sets run only if
# the FINAL6 check passes (zoocheck.py exits 1 below -0.02 points/pair or with missing pairs, which stops the chain).
param([Parameter(Mandatory = $true)][string]$cand)
while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain(78|79|80|80b|81|82a|83)[.]ps1' }) { Start-Sleep 30 }
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")   # one chain writes lab/results at a time
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }   # a killed holder still hands it over
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"
& $py lab/league.py --fast --out lab/results/r2_final6.jsonl --cells lab/cells/r2s6.txt --workers 8 "$s/$cand.yaml" *> "lab/results/r2_r2s6_82b_$cand.log"; Step "r2s6"
& $py lab/r2_tools/zoocheck.py $cand --base ecd20 *> "lab/results/zoocheck_82b_$cand.log"; Step "FINAL6 eligibility (lab/V20_PLAN.md 11.4 step 1)"
& $py lab/r2_tools/gatecheck.py --base-only *> "lab/results/gatebase_82b_$cand.log"; Step "base rows complete"
& $py lab/league.py --fast --out lab/results/r2_final8.jsonl --opps lab/archetypes/r2final8.txt --seeds lab/seeds/final8_20.txt --scenario perch_offense --both --workers 8 "$s/$cand.yaml" *> "lab/results/r2_final8_82b_$cand.log"; Step "final8"
& $py lab/league.py --fast --out lab/results/r2_rlttval.jsonl --opps lab/archetypes/rltt_val.txt --seeds lab/seeds/final8_20.txt --scenario perch_offense --both --workers 8 "$s/$cand.yaml" *> "lab/results/r2_rlttval82b_$cand.log"; Step "rltt_val"
& $py lab/league.py --fast --out lab/results/r2_neutral.jsonl --opps lab/archetypes/perch.txt --seeds lab/seeds/perch_screen10.txt --scenario neutral_duel --both --workers 8 "$s/$cand.yaml" *> "lab/results/r2_neu82b_$cand.log"; Step "neutral"
& $py lab/r2_tools/gatecheck.py $cand *> "lab/results/gate_82b_$cand.log"; Step "GATE verdict (lab/r2_tools/gatecheck.py)"
