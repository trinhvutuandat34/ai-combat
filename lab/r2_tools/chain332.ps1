# chain332 = PAT stage daemon (lab/FINALS_PLAN.md 11-24 22:55 PAT): waits for the probe read (chain331 ->
# lab/results/pat_probe.txt), then follows the registered verdicts: DEV (pat_d1 / pat_d2 -> pat_dev.txt) -> GATE
# (pat_ga / pat_gb / pat_id + battery -> pat_gate.txt) -> FINAL check (pat_f2 / pat_f1 -> pat_final.txt). Stops at the
# first stage that gives no lead / FAIL. league.py --fast, 8 workers. Status lab/results/pat_status.txt
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/pat_status.txt"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
function T($n) { if ($n -eq "cmb1_a5rl7") { "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml" } else { "my_agents/_sweep/finals/pat/$n.yaml" } }
Log "daemon wait"
while (-not (Select-String -Path $st -Pattern "probe read exit" -Quiet)) { Start-Sleep -Seconds 30 }
$m = Select-String -Path lab/results/pat_probe.txt -Pattern "^PROBE LEADS = (.+)$"
if (-not $m -or $m.Matches[0].Groups[1].Value.Trim() -eq "none") { Log "daemon stop: no probe lead"; exit }
$leads = $m.Matches[0].Groups[1].Value.Trim().Split(" ")
Log "DEV start $($leads -join ' ')"
$trees = @(T "cmb1_a5rl7") + ($leads | ForEach-Object { T $_ })
& $py lab/league.py --out lab/results/pat_d1.jsonl --cells lab/_chk/pat_dev_trap.txt --fast --workers 8 @trees *> lab/results/pat_d1.log
& $py lab/league.py --out lab/results/pat_d2.jsonl --cells lab/_chk/pat_dev_broad.txt --fast --workers 8 @trees *> lab/results/pat_d2.log
cmd /c "$py lab/results/finals_scratch/patscore.py dev $($leads -join ' ') > lab\results\pat_dev.txt 2>&1"
$m = Select-String -Path lab/results/pat_dev.txt -Pattern "^DEV LEAD = (\S+)"
if (-not $m -or $m.Matches[0].Groups[1].Value -eq "none") { Log "daemon stop: DEV no lead"; exit }
$lead = $m.Matches[0].Groups[1].Value
Log "GATE start $lead"
$trees = @((T "cmb1_a5rl7"), (T $lead))
& $py lab/league.py --out lab/results/pat_ga.jsonl --cells lab/_chk/pat_gate_a.txt --fast --workers 8 @trees *> lab/results/pat_ga.log
& $py lab/league.py --out lab/results/pat_gb.jsonl --cells lab/_chk/pat_gate_b.txt --fast --workers 8 @trees *> lab/results/pat_gb.log
& $py lab/league.py --out lab/results/pat_id.jsonl --cells lab/_chk/pat_id_cells.txt --fast --workers 8 (T $lead) *> lab/results/pat_id.log
& $py lab/r2_tools/battery.py (T $lead) "batt_$lead" --workers 8 *> "lab/results/batt_$lead.log"
cmd /c "$py lab/results/finals_scratch/patscore.py gate $lead > lab\results\pat_gate.txt 2>&1"
if (-not (Select-String -Path lab/results/pat_gate.txt -Pattern "^GATE VERDICT PASS" -Quiet)) { Log "daemon stop: GATE FAIL"; exit }
Log "FINAL start $lead"
& $py lab/league.py --out lab/results/pat_f2.jsonl --cells lab/_chk/pat_fin2.txt --fast --workers 8 @trees *> lab/results/pat_f2.log
& $py lab/league.py --out lab/results/pat_f1.jsonl --cells lab/_chk/pat_f1_cells.txt --fast --workers 8 (T $lead) *> lab/results/pat_f1.log
cmd /c "$py lab/results/finals_scratch/patscore.py final $lead > lab\results\pat_final.txt 2>&1"
Log "daemon done"
