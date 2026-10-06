while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain25' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/r2_tools/mk_r4.py --all | Out-Null   # candidates are git-ignored: rebuild them first (deterministic)
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
& $py lab/league.py --fast --out lab/results/r2dev.jsonl --opps lab/archetypes/r2_abatt.txt --seeds lab/seeds/r2_scr5.txt --scenario perch_offense --side red --workers 8 "$s/y29.yaml" "$s/bm40.yaml" "$s/bm35.yaml" "$s/bm45.yaml" "$s/bl40.yaml" "$s/bu40.yaml" my_agents/SUBMIT_apex_v17.yaml *> lab/results/r2_def26.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
