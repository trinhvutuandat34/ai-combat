while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'gate4' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/r2_tools/mk_r4.py --all | Out-Null   # candidates are git-ignored: rebuild them first (deterministic)
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
# slow-guard-only deck floors (fast-dive guard stays 3,500 after dl25's offense crash): defense lossA + offense offA
& $py lab/league.py --fast --out lab/results/r2_cellsA.jsonl --cells lab/cells/offA.txt --workers 8 "$s/ds25.yaml" "$s/ds30.yaml" "$s/ds25l.yaml" *> lab/results/r2_offA45.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
& $py lab/league.py --fast --out lab/results/r2_cellsA.jsonl --cells lab/cells/lossA.txt --workers 8 "$s/ds25.yaml" "$s/ds30.yaml" "$s/ds25l.yaml" *> lab/results/r2_cellsA45.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
