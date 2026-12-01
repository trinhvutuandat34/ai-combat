# oracle: what open-loop opening (then V19) survives / wins vs RL-grade attackers on the real red_rl perch seeds
while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain5[5789]\.ps1|chain6[0-689]\.ps1' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/oracle2.py --opp lab/archetypes/rlfam_dev/rlf_04.yaml --seeds 1213749940,296029404 --gens 10 --pop 40 --k 6 --fallback my_agents/SUBMIT_apex_v19.yaml --out lab/results/oracle_rlf04.jsonl *> lab/results/oracle_rlf04.log; Step "oracle rlf04"
& $py lab/r2_tools/oracle2.py --opp lab/archetypes/rlfam_dev/rlf_08.yaml --seeds 1213749940 --gens 10 --pop 40 --k 6 --fallback my_agents/SUBMIT_apex_v19.yaml --out lab/results/oracle_rlf08.jsonl *> lab/results/oracle_rlf08.log; Step "oracle rlf08"
