# chain338 = AIM1 stage daemon (lab/FINALS_PLAN.md 11-25 00:09 AIM1): waits for the R2 read (chain337), then follows the
# registered verdicts: DEV (aim1_dev, full games -> aim1_dev.txt) -> GATE (aim1_ga / aim1_gb / aim1_id + battery ->
# aim1_gate.txt) -> FINAL (aim1_f3 / aim1_f1 / aim1_f2 -> aim1_final.txt). league.py --fast, 6 workers.
# Status lab/results/aim1_status.txt
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/aim1_status.txt"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
function T($n) { if ($n -eq "cmb1_a5rl7") { "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml" } else { "my_agents/_sweep/finals/aim1/$n.yaml" } }
$sc = "lab/results/finals_scratch/aim1score.py"
Log "daemon wait"
while (-not (Select-String -Path $st -Pattern "R2 read exit|^stop" -Quiet)) { Start-Sleep -Seconds 30 }
$m = Select-String -Path lab/results/aim1_r2_read.txt -Pattern "^R2 LEADS = (.+)$"
if (-not $m -or $m.Matches[0].Groups[1].Value.Trim() -eq "none") { Log "daemon stop: no R2 lead"; exit }
$leads = $m.Matches[0].Groups[1].Value.Trim().Split(" ")
Log "DEV start $($leads -join ' ')"
$trees = @(T "cmb1_a5rl7") + ($leads | ForEach-Object { T $_ })
& $py lab/league.py --out lab/results/aim1_dev.jsonl --cells lab/_chk/aim1_dev.txt --fast --workers 6 @trees *> lab/results/aim1_dev.log; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE (killed or failed games; relaunch resumes)"; exit 1 }
cmd /c "$py $sc dev $($leads -join ' ') > lab\results\aim1_dev.txt 2>&1"
$m = Select-String -Path lab/results/aim1_dev.txt -Pattern "^DEV LEAD = (\S+)"
if (-not $m -or $m.Matches[0].Groups[1].Value -eq "none") { Log "daemon stop: DEV no lead"; exit }
$lead = $m.Matches[0].Groups[1].Value
Log "GATE start $lead"
$trees = @((T "cmb1_a5rl7"), (T $lead))
& $py lab/league.py --out lab/results/aim1_ga.jsonl --cells lab/_chk/aim1_ga.txt --fast --workers 6 @trees *> lab/results/aim1_ga.log; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE (killed or failed games; relaunch resumes)"; exit 1 }
& $py lab/league.py --out lab/results/aim1_gb.jsonl --cells lab/_chk/aim1_gb.txt --fast --workers 6 @trees *> lab/results/aim1_gb.log; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE (killed or failed games; relaunch resumes)"; exit 1 }
& $py lab/league.py --out lab/results/aim1_id.jsonl --cells lab/_chk/aim1_id.txt --fast --workers 6 (T $lead) *> lab/results/aim1_id.log; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE (killed or failed games; relaunch resumes)"; exit 1 }
& $py lab/r2_tools/battery.py (T $lead) "batt_$lead" --workers 6 *> "lab/results/batt_$lead.log"
cmd /c "$py $sc gate $lead > lab\results\aim1_gate.txt 2>&1"
if (-not (Select-String -Path lab/results/aim1_gate.txt -Pattern "^GATE VERDICT PASS" -Quiet)) { Log "daemon stop: GATE FAIL"; exit }
Log "FINAL start $lead"
& $py lab/league.py --out lab/results/aim1_f3.jsonl --cells lab/_chk/aim1_f3.txt --fast --workers 6 @trees *> lab/results/aim1_f3.log; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE (killed or failed games; relaunch resumes)"; exit 1 }
& $py lab/league.py --out lab/results/aim1_f1.jsonl --cells lab/_chk/aim1_f1.txt --fast --workers 6 (T $lead) *> lab/results/aim1_f1.log; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE (killed or failed games; relaunch resumes)"; exit 1 }
& $py lab/league.py --out lab/results/aim1_f2.jsonl --cells lab/_chk/fin2_bf.txt --fast --workers 6 (T $lead) *> lab/results/aim1_f2.log; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE (killed or failed games; relaunch resumes)"; exit 1 }
cmd /c "$py $sc final $lead > lab\results\aim1_final.txt 2>&1"
Log "daemon done"
