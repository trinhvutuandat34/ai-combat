# R3 butterfly release pipeline for ONE candidate (lab/R3_BF_PLAN.md 1c / 3). Pre-registered order:
#   -stage val   : validation  bf_vlad (149) x bf_val6, sides alternating, paired vs ApexV20 -> lab/results/bf_val.jsonl
#   -stage gate  : one-shot gate bf_gate (161) x bf_test8, paired vs ApexV20 -> lab/results/bf_gate.jsonl
#   -stage extra : standard-WEZ neutral_duel sanity (perch.txt x perch_screen10 --both, base ecd20 rows in
#                  regr_v3100_neutral.jsonl) + training-centre battery (must complete without DQ)
param([Parameter(Mandatory = $true)][string]$cand, [Parameter(Mandatory = $true)][ValidateSet("val", "gate", "extra")][string]$stage)
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "my_agents/_sweep/r4/$cand.yaml"
if (-not (Test-Path $c)) { $c = $cand }
$stem = [System.IO.Path]::GetFileNameWithoutExtension($c)
if ($stage -eq "val") {
    & $py lab/league.py --out lab/results/bf_val.jsonl --opps lab/archetypes/bf_vlad.txt --seeds lab/seeds/bf_val6.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml $c *> "lab/results/bfval_$stem.log"
} elseif ($stage -eq "gate") {
    & $py lab/league.py --out lab/results/bf_gate.jsonl --opps lab/archetypes/bf_gate.txt --seeds lab/seeds/bf_test8.txt --scenario butterfly --workers 8 my_agents/SUBMIT_apex_v20.yaml $c *> "lab/results/bfgate_$stem.log"
} else {
    & $py lab/league.py --fast --out lab/results/regr_v3100_neutral.jsonl --opps lab/archetypes/perch.txt --seeds lab/seeds/perch_screen10.txt --scenario neutral_duel --both --workers 8 $c *> "lab/results/bfnd_$stem.log"
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & $py lab/r2_tools/battery.py $c "b340d_$stem" --workers 8 *> "lab/results/b340d_$stem.log"
}
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File "lab/results/bf${stage}_$stem.done"
