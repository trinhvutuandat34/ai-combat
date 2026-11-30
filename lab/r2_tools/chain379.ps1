# chain379 = ALLSCAN (lab/FINALS_PLAN.md 11-29 01:35), diagnostic only.
Set-Location "D:\ai-combat-sdk2"
$env:PYTHONPATH = "lab;lab/r2_tools"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$st = "lab/results/allscan_status.txt"
"start $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st
& ".\.venv\Scripts\python.exe" -u lab/league.py --cells lab/_chk/allscan.txt --out lab/results/allscan.jsonl --workers 8 --fast my_agents/_checkpoints/osfinal.yaml *>> "lab/results/allscan_run.log"
"league exit $LASTEXITCODE $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st
& ".\.venv\Scripts\python.exe" -u lab/r2_tools/b2bscan.py report_all *>> "lab/results/allscan_report.txt"
"scan done $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st
