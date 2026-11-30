# chain340 = PAT3 daemon (lab/FINALS_PLAN.md 11-25 05:50 PAT3): probe (pat3_g / pat3_s / pat3_gs on pat_scan cells ->
# pat3_scan, on the crash panel -> pat3_panel) -> DEV (pat3_d) -> GATE (pat3_g + pat3_id + battery) -> FINAL (pat3_f2 on
# pat_fin2 with base, pat3_f1 on pat_f1_cells). league.py --fast, 4 workers. Status lab/results/pat3_status.txt
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/pat3_status.txt"
$sc = "lab/results/finals_scratch/pat3score.py"
$W = 4
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
function T($n) { if ($n -eq "cmb1_a5rl7") { "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml" } else { "my_agents/_sweep/finals/pat/$n.yaml" } }
function Play($out, $cells, $names) { & $py lab/league.py --out "lab/results/$out.jsonl" --cells "lab/_chk/$cells.txt" --fast --workers $W @($names | ForEach-Object { T $_ }) *> "lab/results/$out.log" }
function Read1($a2, $file, $pat) {
    cmd /c "$py $sc $a2 > lab\results\$file 2>&1"
    $m = Select-String -Path "lab/results/$file" -Pattern $pat
    if ($m) { $m.Matches[0].Groups[1].Value.Trim() } else { "none" }
}
$V = @("pat3_g", "pat3_s", "pat3_gs")
Log "probe start"
Play "pat3_panel" "pat3_panel" $V
Play "pat3_scan" "pat_scan" $V
$leads = Read1 "probe" "pat3_probe.txt" "^PROBE LEADS = (.+)$"
Log "probe -> $leads"
if ($leads -like "none*") { Log "daemon stop: no probe lead"; exit }
Play "pat3_d" "pat3_dev" (@("cmb1_a5rl7") + $leads.Split(" "))
$lead = Read1 "dev $leads" "pat3_dev.txt" "^DEV LEAD = (\S+)"
Log "dev -> $lead"
if ($lead -eq "none") { Log "daemon stop: DEV no lead"; exit }
Play "pat3_g" "pat3_gate" @("cmb1_a5rl7", $lead)
Play "pat3_id" "pat_id_cells" @($lead)
& $py lab/r2_tools/battery.py (T $lead) "batt_$lead" --workers $W *> "lab/results/batt_$lead.log"
$g = Read1 "gate $lead" "pat3_gate.txt" "^GATE VERDICT (\S+)"
Log "gate -> $g"
if ($g -ne "PASS") { Log "daemon stop: GATE FAIL"; exit }
Play "pat3_f2" "pat_fin2" @("cmb1_a5rl7", $lead)
Play "pat3_f1" "pat_f1_cells" @($lead)
$f = Read1 "final $lead" "pat3_final.txt" "^FINAL VERDICT (\S+)"
Log "final -> $f"
Log "daemon done"
