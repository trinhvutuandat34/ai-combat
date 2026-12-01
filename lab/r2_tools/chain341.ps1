# chain341 = PAT4 micro (lab/FINALS_PLAN.md 11-25 07:16 PAT4), design data: 5 variants on the 12 PAT3 crash cells
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/pat4_status.txt"
"micro start $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st
$t = @("pat4_nf", "pat4_la10", "pat4_sl", "pat4_nfns", "pat4_lasl") | ForEach-Object { "my_agents/_sweep/finals/pat/$_.yaml" }
& $py lab/league.py --out lab/results/pat4_micro.jsonl --cells lab/_chk/pat4_micro.txt --fast --workers 4 @t *> lab/results/pat4_micro.log
"micro exit $LASTEXITCODE $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st
