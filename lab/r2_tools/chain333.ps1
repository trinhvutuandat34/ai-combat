# chain333 = PDT3 SCREEN (lab/FINALS_PLAN.md 11-24 23:33 PDT3): starts at once (4 workers, PAT runs beside it), base
# cmb1_a5rl7 (rows exist) + pdq_01..16 on lab/_chk/pdt_scan.txt (us red = perch defence) -> lab/results/pdt_scan.jsonl
# (league.py --fast, 8 workers); then pdt3score.py probe -> lab/results/pdt3_probe.txt. Status lab/results/pdt3_status.txt
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
"wait $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/pdt3_status.txt
$trees = @("my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml") + ((1..16 | ForEach-Object { "pdq_{0:D2}" -f $_ }) | ForEach-Object { "my_agents/_sweep/finals/pdt/$_.yaml" })
"probe start $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/pdt3_status.txt
& $py lab/league.py --out lab/results/pdt_scan.jsonl --cells lab/_chk/pdt_scan.txt --fast --workers 4 @trees *> lab/results/pdt3_scan.log; if ($LASTEXITCODE -ne 0) { "stop: league exit $LASTEXITCODE $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/pdt3_status.txt; exit 1 }
"probe exit $LASTEXITCODE $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/pdt3_status.txt
cmd /c "$py lab/results/finals_scratch/pdt3score.py probe > lab\results\pdt3_probe.txt 2>&1"
"probe read exit $LASTEXITCODE $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/pdt3_status.txt
