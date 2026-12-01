Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/r2_tools/mk_r4.py --all | Out-Null   # candidates are git-ignored: rebuild them first (deterministic)
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
# V19 screen A (d1 stopped at 365 cells: clearly negative): paired re-test of ApexV18's lost / won / offense cells (lab/cells/lossA.txt; V18 rows copied in)
& $py lab/league.py --fast --out lab/results/r2_cellsA.jsonl --cells lab/cells/lossA.txt --workers 8 "$s/bm15.yaml" "$s/bpu.yaml" "$s/b0.yaml" *> lab/results/r2_cellsA40b.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
