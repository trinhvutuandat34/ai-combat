Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
# wait for screen A (d1, bm15, bpu, b0 = aim at the attacker altitude: lateral offset decides the break plane)
while ($true) {
    & $py lab/r2_tools/count_rows.py lab/results/r2_cellsA.jsonl d1 bm15 bpu b0 --min=506 --cells=lab/cells/lossA.txt | Out-Null
    if ($LASTEXITCODE -eq 0) { break }
    if (-not (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain40' })) { break }
    Start-Sleep 30
}
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain40' } | ForEach-Object { & taskkill /PID $_.ProcessId /T /F | Out-Null }
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'r2_cellsA.jsonl' -and $_.CommandLine -notmatch 'count_rows' } | ForEach-Object { & taskkill /PID $_.ProcessId /T /F | Out-Null }
Start-Sleep 5
& $py lab/r2_tools/mk_r4.py --all | Out-Null   # candidates are git-ignored: rebuild them first (deterministic)
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
# V19 screen B: straight-head-on approach without the 0.5 s lead (hp1 HCA>=160, hps = hp1 + stable gun on straight passes)
& $py lab/league.py --fast --out lab/results/r2_cellsA.jsonl --cells lab/cells/lossA.txt --workers 8 "$s/hp1.yaml" "$s/hps.yaml" *> lab/results/r2_cellsA41.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
