# chain371 = PX2 daemon (lab/FINALS_PLAN.md 11-28 02:3x PX2): probe on px_low (3 cands; blo_15 / px_p4 rows seeded
# from px_low.jsonl) -> lead -> confirm px2_low2 + px2_broad2 + nx_id + battery -> px2score.py. Status px2_status.txt
param([int]$W = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/px2_status.txt"
$SC = "lab/results/finals_scratch/px2score.py"
$B = "my_agents/_checkpoints/blo_15.yaml"
$P = "my_agents/_sweep/finals/px2"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
function Play($out, $cells, $trees) { & $py lab/league.py --out "lab/results/$out.jsonl" --cells "lab/_chk/$cells.txt" --fast --workers $W @trees *> "lab/results/$out.log"; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE on $out (relaunch resumes)"; exit 1 }; Log "played $out" }
Log "PX2 start"
if (-not (Test-Path "lab/results/px2_probe.jsonl")) { Copy-Item "lab/results/px_low.jsonl" "lab/results/px2_probe.jsonl" }
$V = @("px2_b5", "px2_b5l4", "px2_b10l4")
Play "px2_probe" "px_low" (@($B, "my_agents/_sweep/finals/combo/px_p4.yaml") + ($V | ForEach-Object { "$P/$_.yaml" }))
cmd /c "$py $SC probe > lab\results\px2_probe_score.txt 2>&1"
$m = Select-String -Path "lab/results/px2_probe_score.txt" -Pattern '^PX2 PROBE LEAD (\S+)'
$Lead = $m.Matches[0].Groups[1].Value
Log "probe lead -> $Lead"
if ($Lead -eq "none" -or -not $Lead) { Log "daemon done (no probe qualifier)"; exit 0 }
$T2 = @($B, "$P/$Lead.yaml")
Play "px2_low2" "px2_low2" $T2
Play "px2_broad2" "px2_broad2" $T2
Play "px2_id" "nx_id" $T2
& $py lab/r2_tools/battery.py $T2[1] "batt_$Lead" --workers $W *> "lab/results/batt_$Lead.log"
Log "battery exit $LASTEXITCODE"
cmd /c "$py $SC confirm $Lead > lab\results\px2_score.txt 2>&1"
$ok = Select-String -Path "lab/results/px2_score.txt" -Pattern '^PX2 PASS' -Quiet
Log "px2 -> $(if ($ok) { 'PASS' } else { 'FAIL' })"
Log "daemon done"
