# chain313 = PD DEV (FINALS_PLAN 11-24 14:31): os1f_xp19 + the probe qualifiers listed in lab/results/pd_dev_cands.txt
# (one tree path per line, at most 2) on lab/_chk/pd_dev_cells.txt (168, we red). 3 workers. Rows lab/results/pdd.jsonl,
# marker lab/results/pdd.done. Score: pdscore.py dev CAND [CAND]
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
$c = @(Get-Content lab/results/pd_dev_cands.txt | ForEach-Object { $_.Trim() } | Where-Object { $_ -and -not $_.StartsWith('#') })
& $py lab/league.py --out lab/results/pdd.jsonl --cells lab/_chk/pd_dev_cells.txt --fast --workers 3 my_agents/_sweep/finals/os1/os1f_xp19.yaml @c *> lab/results/pdd.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/pdd.done
