# chain327 = FINAL2 confirmation test (lab/FINALS_PLAN.md 11-24 21:12 FINAL2): os1f_xp19 + cmb1_a5rl7 on
# lab/_chk/fin2_bf.txt -> lab/results/fin2_bf.jsonl, then lab/_chk/fin2_neu.txt -> fin2_neu.jsonl (league.py --fast,
# 8 workers); then fin2read.py -> lab/results/fin2_read.txt. Status lab/results/fin2_status.txt
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$trees = @("my_agents/_sweep/finals/os1/os1f_xp19.yaml", "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml")
"start $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/fin2_status.txt
& $py lab/league.py --out lab/results/fin2_bf.jsonl --cells lab/_chk/fin2_bf.txt --fast --workers 8 @trees *> lab/results/fin2_bf.log
"bf exit $LASTEXITCODE $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/fin2_status.txt
& $py lab/league.py --out lab/results/fin2_neu.jsonl --cells lab/_chk/fin2_neu.txt --fast --workers 8 @trees *> lab/results/fin2_neu.log
"neu exit $LASTEXITCODE $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/fin2_status.txt
cmd /c "$py lab/results/finals_scratch/fin2read.py > lab\results\fin2_read.txt 2>&1"
"read exit $LASTEXITCODE $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/fin2_status.txt
