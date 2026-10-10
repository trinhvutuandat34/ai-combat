# offense kill-time variants (live tiebreak): offense side only vs rlfam_dev x perch_dev20 and FINAL6 offense cells
while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain57\.ps1' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"
& $py lab/league.py --fast --out lab/results/r2_rlfam.jsonl --opps lab/archetypes/rlfam_dev.txt --seeds lab/seeds/perch_dev20.txt --scenario perch_offense --side blue --workers 8 "$s/okeep.yaml" "$s/orp.yaml" *> lab/results/r2_rlfam58.log; Step "rlfam off"
& $py lab/league.py --fast --out lab/results/r2_final6.jsonl --cells lab/cells/off6.txt --workers 8 "$s/okeep.yaml" "$s/orp.yaml" "$s/gs8.yaml" *> lab/results/r2_off6_58.log; Step "off6"
