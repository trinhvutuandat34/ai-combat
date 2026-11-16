# R3 milestone 2: wait until the v3 evolution loop has logged generation 18, stop it (lab/evo/STOP), freeze the champion,
# VALIDATE it paired vs ApexV23's butterfly branch on bf_val2lad x bf_val2_6 (-> lab/results/bf_val2.jsonl), resume the loop.
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$env:PYTHONIOENCODING = 'utf-8'
while ($true) {
    $g = (Get-Content lab/evo/state.json -Raw | ConvertFrom-Json).gen
    if ($g -ge 18) { break }
    Start-Sleep -Seconds 120
}
New-Item -ItemType File -Path lab/evo/STOP -Force | Out-Null
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/r2_tools/bfevo.py export --out my_agents/_sweep/evo/milestone_m2.yaml *> lab/evo/milestone_m2.txt
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/bf_val2.jsonl --opps lab/archetypes/bf_val2lad.txt --seeds lab/seeds/bf_val2_6.txt --scenario butterfly --workers 8 my_agents/_sweep/r4/bfc_oc_lo_hs.yaml my_agents/_sweep/evo/milestone_m2.yaml *> lab/results/bf_val2_m2.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_val2_m2.done
Remove-Item lab/evo/STOP -ErrorAction SilentlyContinue
Remove-Item lab/evo/stopped.txt -ErrorAction SilentlyContinue
while (-not (Test-Path lab/evo/STOP)) {
    & $py lab/r2_tools/bfevo.py gen *>> lab/evo/evo.log
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
"stopped" | Out-File lab/evo/stopped.txt
