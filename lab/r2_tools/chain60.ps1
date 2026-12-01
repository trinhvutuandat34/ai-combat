# sticky-abort neighbourhood vs the RL-grade family (defense side) + a360 on the FINAL6 R2 pairs (diverse zoo)
while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain57\.ps1|chain58\.ps1|chain59\.ps1' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"
& $py lab/league.py --fast --out lab/results/r2_rlfam.jsonl --opps lab/archetypes/rlfam_dev.txt --seeds lab/seeds/perch_dev20.txt --scenario perch_offense --side red --workers 8 "$s/a370.yaml" "$s/a350.yaml" "$s/a340.yaml" *> lab/results/r2_rlfam60.log; Step "rlfam def"
& $py lab/league.py --fast --out lab/results/r2_final6.jsonl --cells lab/cells/r2s6.txt --workers 8 "$s/a360.yaml" *> lab/results/r2_r2s6_60.log; Step "r2s6"
