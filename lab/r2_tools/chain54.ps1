# V20 head-on gunnery on the lab zoo: headon + neutral scenarios (perch.txt x perch_screen10, both sides) for V19 / hs65 / ns8
while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain53' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"
& $py lab/league.py --fast --out lab/results/r2_v20ho.jsonl --opps lab/archetypes/perch.txt --seeds lab/seeds/perch_screen10.txt --scenario headon --scenario neutral --both --workers 8 my_agents/SUBMIT_apex_v19.yaml "$s/hs65.yaml" "$s/ns8.yaml" *> lab/results/r2_v20ho54.log; Step "ho zoo"
