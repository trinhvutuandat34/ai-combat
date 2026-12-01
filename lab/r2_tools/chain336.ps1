# chain336 = PAT2 stage daemon (lab/FINALS_PLAN.md 11-24 23:53 PAT2): waits for the probe read (chain335 ->
# lab/results/pat2_probe.txt), then follows the registered verdicts: DEV (pat2_d1 / pat2_d2 -> pat2_dev.txt) -> GATE
# (pat2_ga / pat2_gb / pat2_id + battery -> pat2_gate.txt) -> FINAL check (pat2_f2 / pat2_f1 -> pat2_final.txt). Stops at the
# first stage that gives no lead / FAIL. league.py --fast, 4 workers. Status lab/results/pat2_status.txt
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/pat2_status.txt"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
function T($n) { if ($n -eq "cmb1_a5rl7") { "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml" } else { "my_agents/_sweep/finals/pat/$n.yaml" } }
Log "daemon wait"
while (-not (Select-String -Path $st -Pattern "probe read exit" -Quiet)) { Start-Sleep -Seconds 30 }
$m = Select-String -Path lab/results/pat2_probe.txt -Pattern "^PROBE LEADS = (.+)$"
if (-not $m -or $m.Matches[0].Groups[1].Value.Trim() -eq "none") { Log "daemon stop: no probe lead"; exit }
$leads = $m.Matches[0].Groups[1].Value.Trim().Split(" ")
Log "DEV start $($leads -join ' ')"
$trees = @(T "cmb1_a5rl7") + ($leads | ForEach-Object { T $_ })
& $py lab/league.py --out lab/results/pat2_d1.jsonl --cells lab/_chk/pat_dev_trap.txt --fast --workers 4 @trees *> lab/results/pat2_d1.log
& $py lab/league.py --out lab/results/pat2_d2.jsonl --cells lab/_chk/pat_dev_broad.txt --fast --workers 4 @trees *> lab/results/pat2_d2.log
cmd /c "$py lab/results/finals_scratch/pat2score.py dev $($leads -join ' ') > lab\results\pat2_dev.txt 2>&1"
$m = Select-String -Path lab/results/pat2_dev.txt -Pattern "^DEV LEAD = (\S+)"
if (-not $m -or $m.Matches[0].Groups[1].Value -eq "none") { Log "daemon stop: DEV no lead"; exit }
$lead = $m.Matches[0].Groups[1].Value
Log "GATE start $lead"
$trees = @((T "cmb1_a5rl7"), (T $lead))
& $py lab/league.py --out lab/results/pat2_ga.jsonl --cells lab/_chk/pat_gate_a.txt --fast --workers 4 @trees *> lab/results/pat2_ga.log
& $py lab/league.py --out lab/results/pat2_gb.jsonl --cells lab/_chk/pat_gate_b.txt --fast --workers 4 @trees *> lab/results/pat2_gb.log
& $py lab/league.py --out lab/results/pat2_id.jsonl --cells lab/_chk/pat_id_cells.txt --fast --workers 4 (T $lead) *> lab/results/pat2_id.log
& $py lab/r2_tools/battery.py (T $lead) "batt_$lead" --workers 4 *> "lab/results/batt_$lead.log"
cmd /c "$py lab/results/finals_scratch/pat2score.py gate $lead > lab\results\pat2_gate.txt 2>&1"
if (-not (Select-String -Path lab/results/pat2_gate.txt -Pattern "^GATE VERDICT PASS" -Quiet)) { Log "daemon stop: GATE FAIL"; exit }
Log "FINAL start $lead"
& $py lab/league.py --out lab/results/pat2_f2.jsonl --cells lab/_chk/pat_fin2.txt --fast --workers 4 @trees *> lab/results/pat2_f2.log
& $py lab/league.py --out lab/results/pat2_f1.jsonl --cells lab/_chk/pat_f1_cells.txt --fast --workers 4 (T $lead) *> lab/results/pat2_f1.log
cmd /c "$py lab/results/finals_scratch/pat2score.py final $lead > lab\results\pat2_final.txt 2>&1"
Log "daemon done"
