# chain331 = PAT PROBE (lab/FINALS_PLAN.md 11-24 22:55 PAT): waits for the PDT daemon (chain329) to end, then base
# cmb1_a5rl7 + pat_lo / pat_lo15 / pat_losh on lab/_chk/pat_scan.txt (us blue = perch attack) -> lab/results/pat_scan.jsonl
# (league.py --fast, 8 workers); then patscore.py probe -> lab/results/pat_probe.txt. Status lab/results/pat_status.txt
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
"wait $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/pat_status.txt
while (-not (Select-String -Path lab/results/pdt_status.txt -Pattern "daemon done|daemon stop" -Quiet)) { Start-Sleep -Seconds 20 }
$trees = @("my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml") + (@("pat_lo", "pat_lo15", "pat_losh") | ForEach-Object { "my_agents/_sweep/finals/pat/$_.yaml" })
"probe start $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/pat_status.txt
& $py lab/league.py --out lab/results/pat_scan.jsonl --cells lab/_chk/pat_scan.txt --fast --workers 8 @trees *> lab/results/pat_scan.log
"probe exit $LASTEXITCODE $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/pat_status.txt
cmd /c "$py lab/results/finals_scratch/patscore.py probe > lab\results\pat_probe.txt 2>&1"
"probe read exit $LASTEXITCODE $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/pat_status.txt
