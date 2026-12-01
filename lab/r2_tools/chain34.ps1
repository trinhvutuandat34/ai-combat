while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain33' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/r2_tools/mk_r4.py --all | Out-Null   # candidates are git-ignored: rebuild them first (deterministic)
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
# WIDE robustness sweep: 114 blind opponents (3 independent unseen sets + adopters + runners), both roles
& $py lab/league.py --fast --out lab/results/r2_wide.jsonl --opps lab/archetypes/wide.txt --seeds lab/seeds/r2_w3.txt --scenario perch_offense --both --workers 8 my_agents/SUBMIT_apex_v18.yaml "$s/dv3.yaml" *> lab/results/r2_wide.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
