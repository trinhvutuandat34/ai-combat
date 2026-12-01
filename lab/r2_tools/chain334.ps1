# chain334 = PDT3 stage daemon (lab/FINALS_PLAN.md 11-24 23:33 PDT3): waits for the screen read (chain333 ->
# lab/results/pdt3_probe.txt), then follows the registered verdicts: DEV (pdt3_d1 / pdt3_d2 -> pdt3_dev.txt) -> GATE
# (pdt3_ga / pdt3_gb / pdt3_id + battery -> pdt3_gate.txt) -> FINAL check (pdt3_f2 / pdt3_f1 -> pdt3_final.txt). Stops at the
# first stage that gives no lead / FAIL. league.py --fast, 8 workers. Status lab/results/pdt3_status.txt
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/pdt3_status.txt"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
function T($n) { if ($n -eq "cmb1_a5rl7") { "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml" } else { "my_agents/_sweep/finals/pdt/$n.yaml" } }
Log "daemon wait"
while (-not (Select-String -Path $st -Pattern "probe read exit" -Quiet)) { Start-Sleep -Seconds 30 }
$m = Select-String -Path lab/results/pdt3_probe.txt -Pattern "^PROBE LEADS = (.+)$"
if (-not $m -or $m.Matches[0].Groups[1].Value.Trim() -eq "none") { Log "daemon stop: no probe lead"; exit }
$leads = $m.Matches[0].Groups[1].Value.Trim().Split(" ")
Log "DEV start $($leads -join ' ')"
$trees = @(T "cmb1_a5rl7") + ($leads | ForEach-Object { T $_ })
& $py lab/league.py --out lab/results/pdt3_d1.jsonl --cells lab/_chk/pdt_dev_trap.txt --fast --workers 8 @trees *> lab/results/pdt3_d1.log; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE (killed or failed games; relaunch resumes)"; exit 1 }
& $py lab/league.py --out lab/results/pdt3_d2.jsonl --cells lab/_chk/pdt_dev_broad.txt --fast --workers 8 @trees *> lab/results/pdt3_d2.log; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE (killed or failed games; relaunch resumes)"; exit 1 }
cmd /c "$py lab/results/finals_scratch/pdt3score.py dev $($leads -join ' ') > lab\results\pdt3_dev.txt 2>&1"
$m = Select-String -Path lab/results/pdt3_dev.txt -Pattern "^DEV LEAD = (\S+)"
if (-not $m -or $m.Matches[0].Groups[1].Value -eq "none") { Log "daemon stop: DEV no lead"; exit }
$lead = $m.Matches[0].Groups[1].Value
Log "GATE start $lead"
$trees = @((T "cmb1_a5rl7"), (T $lead))
& $py lab/league.py --out lab/results/pdt3_ga.jsonl --cells lab/_chk/pdt_gate_a.txt --fast --workers 8 @trees *> lab/results/pdt3_ga.log; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE (killed or failed games; relaunch resumes)"; exit 1 }
& $py lab/league.py --out lab/results/pdt3_gb.jsonl --cells lab/_chk/pdt_gate_b.txt --fast --workers 8 @trees *> lab/results/pdt3_gb.log; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE (killed or failed games; relaunch resumes)"; exit 1 }
& $py lab/league.py --out lab/results/pdt3_id.jsonl --cells lab/_chk/pdt_id_cells.txt --fast --workers 8 (T $lead) *> lab/results/pdt3_id.log; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE (killed or failed games; relaunch resumes)"; exit 1 }
& $py lab/r2_tools/battery.py (T $lead) "batt_$lead" --workers 8 *> "lab/results/batt_$lead.log"
cmd /c "$py lab/results/finals_scratch/pdt3score.py gate $lead > lab\results\pdt3_gate.txt 2>&1"
if (-not (Select-String -Path lab/results/pdt3_gate.txt -Pattern "^GATE VERDICT PASS" -Quiet)) { Log "daemon stop: GATE FAIL"; exit }
Log "FINAL start $lead"
& $py lab/league.py --out lab/results/pdt3_f2.jsonl --cells lab/_chk/pdt_fin2.txt --fast --workers 8 @trees *> lab/results/pdt3_f2.log; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE (killed or failed games; relaunch resumes)"; exit 1 }
& $py lab/league.py --out lab/results/pdt3_f1.jsonl --cells lab/_chk/pdt_f1_cells.txt --fast --workers 8 (T $lead) *> lab/results/pdt3_f1.log; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE (killed or failed games; relaunch resumes)"; exit 1 }
cmd /c "$py lab/results/finals_scratch/pdt3score.py final $lead > lab\results\pdt3_final.txt 2>&1"
Log "daemon done"
