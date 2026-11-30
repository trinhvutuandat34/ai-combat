# chain370 = PX daemon (lab/FINALS_PLAN.md 11-28 01:05 PX): px_low + px_broad (blo_15 vs px_p4), nx_id identity,
# battery, pxscore.py. Status lab/results/px_status.txt
param([int]$W = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/px_status.txt"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
$T2 = @("my_agents/_checkpoints/blo_15.yaml", "my_agents/_sweep/finals/combo/px_p4.yaml")
function Play($out, $cells) { & $py lab/league.py --out "lab/results/$out.jsonl" --cells "lab/_chk/$cells.txt" --fast --workers $W @T2 *> "lab/results/$out.log"; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE on $out (relaunch resumes)"; exit 1 }; Log "played $out" }
Log "PX start"
Play "px_low" "px_low"
Play "px_broad" "px_broad"
Play "px_id" "nx_id"
& $py lab/r2_tools/battery.py $T2[1] "batt_px_p4" --workers $W *> "lab/results/batt_px_p4.log"
Log "battery exit $LASTEXITCODE"
cmd /c "$py lab\results\finals_scratch\pxscore.py > lab\results\px_score.txt 2>&1"
$ok = Select-String -Path "lab/results/px_score.txt" -Pattern '^PX PASS' -Quiet
Log "px -> $(if ($ok) { 'PASS' } else { 'FAIL' })"
Log "daemon done"
