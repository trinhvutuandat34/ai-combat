Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/r2_tools/mk_r4.py --all | Out-Null   # candidates are git-ignored: rebuild them first (deterministic)
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
# deck floor 3,000 (lossA +28 +- 26, dHP +10.7k) on ALL FINAL2+FINAL3 defense cells, then lower floors on lossA
& $py lab/league.py --fast --out lab/results/r2_cellsA.jsonl --cells lab/cells/def23.txt --workers 8 "$s/dl30.yaml" *> lab/results/r2_def23_dl30.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
& $py lab/league.py --fast --out lab/results/r2_cellsA.jsonl --cells lab/cells/lossA.txt --workers 8 "$s/dl25.yaml" "$s/dl275.yaml" *> lab/results/r2_cellsA44.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
