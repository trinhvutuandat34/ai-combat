while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain4[01]' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/r2_tools/mk_r4.py --all | Out-Null   # candidates are git-ignored: rebuild them first (deterministic)
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
# head-on fixes (hp1 stopped at ~860: neutral; gs = stable gun only) on ALL FINAL2+FINAL3 defense cells (unweighted; lossA's 10 % win sample is too noisy for hp1: -16 +- 26)
& $py lab/league.py --fast --out lab/results/r2_cellsA.jsonl --cells lab/cells/def23.txt --workers 8 "$s/hps.yaml" "$s/gs.yaml" *> lab/results/r2_def23.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
# V19 screen C: deck floor both ways (deck-area behaviour = +-5 % of defense wins) and the nose-high break
& $py lab/league.py --fast --out lab/results/r2_cellsA.jsonl --cells lab/cells/lossA.txt --workers 8 "$s/dl30.yaml" "$s/dl40.yaml" "$s/bp10.yaml" *> lab/results/r2_cellsA42.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
