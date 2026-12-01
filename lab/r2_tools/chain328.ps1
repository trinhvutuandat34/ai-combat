# chain328 = PDT PROBE (lab/FINALS_PLAN.md 11-24 21:40 PDT): waits for FINAL2 (chain327) to finish, then base
# cmb1_a5rl7 + pdt_a5 / pdt_sh / pdt_shb on lab/_chk/pdt_scan.txt (us red = perch defence) -> lab/results/pdt_scan.jsonl
# (league.py --fast, 8 workers); then pdtscore.py probe -> lab/results/pdt_probe.txt. Status lab/results/pdt_status.txt
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
"wait $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/pdt_status.txt
while (-not (Select-String -Path lab/results/fin2_status.txt -Pattern "read exit" -Quiet)) { Start-Sleep -Seconds 20 }
$trees = @("my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml") + (@("pdt_a5", "pdt_sh", "pdt_shb") | ForEach-Object { "my_agents/_sweep/finals/pdt/$_.yaml" })
"probe start $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/pdt_status.txt
& $py lab/league.py --out lab/results/pdt_scan.jsonl --cells lab/_chk/pdt_scan.txt --fast --workers 8 @trees *> lab/results/pdt_scan.log
"probe exit $LASTEXITCODE $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/pdt_status.txt
cmd /c "$py lab/results/finals_scratch/pdtscore.py probe > lab\results\pdt_probe.txt 2>&1"
"probe read exit $LASTEXITCODE $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/pdt_status.txt
