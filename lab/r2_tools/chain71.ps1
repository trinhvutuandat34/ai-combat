# add-ons tested alone: nose-low break aim on V19 (vbm15/vbm30) and on abf100 (abfbm15), unload when unthreatened on
# abf100 (abfdu10); RL-grade family dev20, defense side
while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain69\.ps1|chain70\.ps1' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"
& $py lab/league.py --fast --out lab/results/r2_rlfam.jsonl --opps lab/archetypes/rlfam_dev.txt --seeds lab/seeds/perch_dev20.txt --scenario perch_offense --side red --workers 8 "$s/abfbm15.yaml" "$s/abfdu10.yaml" "$s/vbm15.yaml" "$s/vbm30.yaml" *> lab/results/r2_rlfam71.log; Step "rlfam def"
