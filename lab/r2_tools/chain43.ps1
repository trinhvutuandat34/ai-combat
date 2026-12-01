while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain42' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/r2_tools/mk_r4.py --all | Out-Null   # candidates are git-ignored: rebuild them first (deterministic)
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
# screen D: doctrine energy_backoff_floor (global G cut below 325 KCAS) 0.8 / 0.3 vs V18's default 0.5
& $py lab/league.py --fast --out lab/results/r2_cellsA.jsonl --cells lab/cells/lossA.txt --workers 8 "$s/eb8.yaml" "$s/eb3.yaml" *> lab/results/r2_cellsA43.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
