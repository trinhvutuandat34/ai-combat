while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'gate6' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/r2_tools/mk_r4.py --all | Out-Null   # candidates are git-ignored: rebuild them first (deterministic)
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
# offense stalemate breaker (V19 + rd_low_yoyo: rundown aim -1500 / -3000 / 0 when behind at 3-5 kft and not closing)
& $py lab/league.py --fast --out lab/results/r2_cellsA.jsonl --cells lab/cells/offA.txt --workers 8 "$s/ly15.yaml" "$s/ly30.yaml" "$s/ly0.yaml" *> lab/results/r2_offA47.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
& $py lab/league.py --fast --out lab/results/r2_cellsA.jsonl --cells lab/cells/lossA.txt --workers 8 "$s/ly15.yaml" "$s/ly30.yaml" "$s/ly0.yaml" *> lab/results/r2_cellsA47.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
