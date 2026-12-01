# resolve a360 vs V19 on 40 more development seeds (rlfam_dev x rldev40, defense side): 20-seed result was
# +0.150 pts/game with a two-way bootstrap interval spanning 0
while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain5[789]\.ps1|chain60\.ps1' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"
& $py lab/league.py --fast --out lab/results/r2_rlfam.jsonl --opps lab/archetypes/rlfam_dev.txt --seeds lab/seeds/rldev40.txt --scenario perch_offense --side red --workers 8 my_agents/SUBMIT_apex_v19.yaml "$s/a360.yaml" "$s/a370.yaml" *> lab/results/r2_rlfam63.log; Step "rldev40"
