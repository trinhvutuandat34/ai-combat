# R3 milestone: after the evolution loop stops (lab/evo/STOP, set after gen 10), freeze the champion, VALIDATE it paired
# vs ApexV23's butterfly branch (bfc_oc_lo_hs) on the fresh cycle-5 validation set (bf_val2lad x bf_val2_6 ->
# lab/results/bf_val2.jsonl), then remove STOP and resume the evolution loop.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONIOENCODING = 'utf-8'
& $py lab/r2_tools/bfevo.py export --out my_agents/_sweep/evo/milestone_g010.yaml *> lab/evo/milestone_g010.txt
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/bf_val2.jsonl --opps lab/archetypes/bf_val2lad.txt --seeds lab/seeds/bf_val2_6.txt --scenario butterfly --workers 8 my_agents/_sweep/r4/bfc_oc_lo_hs.yaml my_agents/_sweep/evo/milestone_g010.yaml *> lab/results/bf_val2_m010.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/bf_val2_m010.done
Remove-Item lab/evo/STOP -ErrorAction SilentlyContinue
Remove-Item lab/evo/stopped.txt -ErrorAction SilentlyContinue
while (-not (Test-Path lab/evo/STOP)) {
    & $py lab/r2_tools/bfevo.py gen *>> lab/evo/evo.log
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
"stopped" | Out-File lab/evo/stopped.txt
