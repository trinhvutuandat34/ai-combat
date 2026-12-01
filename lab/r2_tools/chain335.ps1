# chain335 = PAT2 PROBE (lab/FINALS_PLAN.md 11-24 23:53 PAT2): starts at once, base
# cmb1_a5rl7 + pat_fa / pat_fag / pat_fash on lab/_chk/pat_scan.txt (us blue = perch attack) -> lab/results/pat_scan.jsonl
# (league.py --fast, 4 workers); then pat2score.py probe -> lab/results/pat2_probe.txt. Status lab/results/pat2_status.txt
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
"wait $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/pat2_status.txt
$trees = @("my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml") + (@("pat_fa", "pat_fag", "pat_fash") | ForEach-Object { "my_agents/_sweep/finals/pat/$_.yaml" })
"probe start $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/pat2_status.txt
& $py lab/league.py --out lab/results/pat_scan.jsonl --cells lab/_chk/pat_scan.txt --fast --workers 4 @trees *> lab/results/pat2_scan.log
"probe exit $LASTEXITCODE $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/pat2_status.txt
cmd /c "$py lab/results/finals_scratch/pat2score.py probe > lab\results\pat2_probe.txt 2>&1"
"probe read exit $LASTEXITCODE $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/pat2_status.txt
