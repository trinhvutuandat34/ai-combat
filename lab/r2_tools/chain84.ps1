# Section-12 bait screen, second batch (lab/V20_PLAN.md 12): bl10 / bz10 on the 44 FINAL8 bugout no-contacts, after the
# first batch (bt3 / bt6 / bt10, PID given) has finished.
param([Parameter(Mandatory = $true)][int]$after)
while (Get-Process -Id $after -ErrorAction SilentlyContinue) { Start-Sleep 15 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
& $py lab/r2_tools/mk_r4.py --all | Out-Null
if ($LASTEXITCODE -ne 0) { Write-Error "mk_r4 failed"; exit 1 }
& $py lab/league.py --fast --out lab/results/r2_bait.jsonl --cells lab/cells/bugoutX8.txt --workers 8 my_agents/_sweep/r4/bl10.yaml my_agents/_sweep/r4/bz10.yaml *> lab/results/r2_bait84.log
exit $LASTEXITCODE
