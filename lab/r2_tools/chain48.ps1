
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/r2_tools/mk_r4.py --all | Out-Null   # candidates are git-ignored: rebuild them first (deterministic)
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
# offense stalemate breaker gated to a TURNING stalemate (foe banked 45, we < 350 KCAS): ungated ly15 lost 43/719 offense
& $py lab/league.py --fast --out lab/results/r2_cellsA.jsonl --cells lab/cells/offA.txt --workers 8 "$s/lt15.yaml" "$s/lt30.yaml" *> lab/results/r2_offA48.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
& $py lab/league.py --fast --out lab/results/r2_cellsA.jsonl --cells lab/cells/lossA.txt --workers 8 "$s/lt15.yaml" "$s/lt30.yaml" *> lab/results/r2_cellsA48.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
