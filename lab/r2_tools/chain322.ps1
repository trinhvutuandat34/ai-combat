# chain322 = P3 / P4 DEV (lab/FINALS_PLAN.md 11-24 19:53 P3, 20:04 P4): base p2_regld7 + the probe lead(s) (tree names
# under my_agents/_sweep/finals/p2/, args) on lab/_chk/p3_dev_sa.txt (n 56) -> lab/results/p3d_sa.jsonl and
# lab/_chk/p3_dev_broad.txt (n 208) -> p3d_broad.jsonl; league.py --fast, 8 workers; then the scorer ->
# lab/results/p3d_score.txt. Status lab/results/p3d_status.txt
param([Parameter(Mandatory)][string[]]$leads)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$trees = @("my_agents/_sweep/finals/p2/p2_regld7.yaml") + ($leads | ForEach-Object { "my_agents/_sweep/finals/p2/$_.yaml" })
"start $($leads -join ' ') $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/p3d_status.txt
& $py lab/league.py --out lab/results/p3d_sa.jsonl --cells lab/_chk/p3_dev_sa.txt --fast --workers 8 @trees *> lab/results/p3d_sa.log
"D1 exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/p3d_status.txt
& $py lab/league.py --out lab/results/p3d_broad.jsonl --cells lab/_chk/p3_dev_broad.txt --fast --workers 8 @trees *> lab/results/p3d_broad.log
"D2 exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/p3d_status.txt
cmd /c "$py lab/results/finals_scratch/p3score.py dev $($leads -join ' ') > lab\results\p3d_score.txt 2>&1"
"score exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/p3d_status.txt
