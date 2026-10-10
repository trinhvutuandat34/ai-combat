# nose-low break aim (-1,500 / -3,000) alone and with a360, vs the RL-grade family (defense side)
while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain6[189]\.ps1' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"
& $py lab/league.py --fast --out lab/results/r2_rlfam.jsonl --opps lab/archetypes/rlfam_dev.txt --seeds lab/seeds/perch_dev20.txt --scenario perch_offense --side red --workers 8 "$s/a36bm15.yaml" "$s/a36bm30.yaml" "$s/vbm15.yaml" "$s/vbm30.yaml" *> lab/results/r2_rlfam62.log; Step "rlfam def"
