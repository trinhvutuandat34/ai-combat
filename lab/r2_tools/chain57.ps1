# V20 candidates vs the RL-grade family (rlfam_dev x perch_dev20, both roles = round-2 pairs), paired vs V19
while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain55\.ps1' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"
& $py lab/league.py --fast --out lab/results/r2_rlfam.jsonl --opps lab/archetypes/rlfam_dev.txt --seeds lab/seeds/perch_dev20.txt --scenario perch_offense --both --workers 8 "$s/anb.yaml" "$s/az4.yaml" "$s/ac5.yaml" "$s/hs65.yaml" "$s/gs8.yaml" "$s/a360.yaml" *> lab/results/r2_rlfam57.log; Step "rlfam cands"
