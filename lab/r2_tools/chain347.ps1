# chain347 = S4X arm C daemon (lab/FINALS_PLAN.md 11-25 20:36 S4X): p4c_s4 on dev + gate + fin4 cells, then battery.
param([int]$W = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/s4x_status.txt"
$t = "my_agents/_sweep/finals/p1b/p4c_s4.yaml"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
Log "S4X daemon start"
foreach ($p in @(@("s4x_f3", "aim1_f3"), @("s4x_fb", "bfa_gate"), @("s4x_f4", "p4c_f4"), @("s4x_ga", "aim1_ga"), @("s4x_gb", "aim1_gb"))) {
    & $py lab/league.py --out "lab/results/$($p[0]).jsonl" --cells "lab/_chk/$($p[1]).txt" --fast --workers $W $t *> "lab/results/$($p[0]).log"
    if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE on $($p[0]) (relaunch resumes)"; exit 1 }
    Log "$($p[0]) done"
}
& $py lab/r2_tools/battery.py $t "batt_p4c_s4" --workers $W *> "lab/results/batt_p4c_s4.log"
Log "battery done"
Log "daemon done"
