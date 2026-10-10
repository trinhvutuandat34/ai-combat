# head-on precision add-on (abfhs = abf100 + stable straight head-on) where it matters: neutral_duel and headon vs the
# RL-grade family and vs a V19 mirror (finals league = neutral_duel; training centre = headon/neutral)
while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain69\.ps1|chain70\.ps1|chain71\.ps1' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"
& $py lab/league.py --fast --out lab/results/r2_rlfam_neu.jsonl --opps lab/archetypes/rlfam_dev.txt --seeds lab/seeds/perch_screen10.txt --scenario neutral_duel --scenario headon --both --workers 8 my_agents/SUBMIT_apex_v19.yaml "$s/abf100.yaml" "$s/abfhs.yaml" *> lab/results/r2_rlfam_neu72.log; Step "rlfam neutral/headon"
