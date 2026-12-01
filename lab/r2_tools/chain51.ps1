# V20 screen C: head-on gunnery candidates vs RL-style precise stand-ins (headon / neutral / neutral_duel, both sides, pass scan)
while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain49|chain50' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"
& $py lab/league.py --out lab/results/r2_v20rlstyle.jsonl --opps lab/archetypes/r2_rlstyle.txt --seeds lab/seeds/perch_screen10.txt --scenario headon --scenario neutral --scenario neutral_duel --both --workers 8 my_agents/SUBMIT_apex_v19.yaml "$s/hp65.yaml" "$s/np8.yaml" "$s/np5.yaml" "$s/np12.yaml" "$s/hs65.yaml" *> lab/results/r2_v20rlstyle.log; Step "rlstyle"
