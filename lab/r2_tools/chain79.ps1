# V19 on the tight family (lab/V20_PLAN.md 11): is ApexV20's held break worse than V19's chatter vs tight trackers?
# Decides V20 vs V19 as the fallback entry; not part of the V21 selection rule.
while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain78[.]ps1' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/league.py --fast --out lab/results/r2_rltt.jsonl --opps lab/archetypes/rltt_dev.txt --seeds lab/seeds/perch_dev20.txt --scenario perch_offense --side red --workers 8 my_agents/SUBMIT_apex_v19.yaml *> lab/results/r2_rltt79.log; Step "rltt dev20 V19"
