while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'gate5' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/r2_tools/mk_r4.py --all | Out-Null   # candidates are git-ignored: rebuild them first (deterministic)
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
# ds25 + low-altitude level break (dsb) / fast-guard extend recovery (dsf), lower floors (ds25 = 2,500: lossA +50 +- 21, offA 719-0): offense crash check first, then defense
& $py lab/league.py --fast --out lab/results/r2_cellsA.jsonl --cells lab/cells/offA.txt --workers 8 "$s/dsb.yaml" "$s/dsf.yaml" "$s/ds225.yaml" "$s/ds20.yaml" *> lab/results/r2_offA46.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
& $py lab/league.py --fast --out lab/results/r2_cellsA.jsonl --cells lab/cells/lossA.txt --workers 8 "$s/dsb.yaml" "$s/dsf.yaml" "$s/ds225.yaml" "$s/ds20.yaml" *> lab/results/r2_cellsA46.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
