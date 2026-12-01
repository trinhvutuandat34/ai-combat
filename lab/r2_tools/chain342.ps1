# chain342 = PAT4 daemon (lab/FINALS_PLAN.md 11-25 07:16 PAT4): SCREEN (args = variant names; pat_scan cells -> pat4_scan,
# panel rows already in pat4_micro) -> DEV (pat4_d on pat3_dev) -> GATE (pat4_g on pat3_gate + pat4_id + battery) ->
# FINAL (pat4_f2 on pat_fin2 with base, pat4_f1 on pat_f1_cells). league.py --fast, 4 workers. Status pat4_status.txt
param([Parameter(Mandatory)][string[]]$V)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/pat4_status.txt"
$sc = "lab/results/finals_scratch/pat4score.py"
$W = 4
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
function T($n) { if ($n -eq "cmb1_a5rl7") { "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml" } else { "my_agents/_sweep/finals/pat/$n.yaml" } }
function Play($out, $cells, $names) { & $py lab/league.py --out "lab/results/$out.jsonl" --cells "lab/_chk/$cells.txt" --fast --workers $W @($names | ForEach-Object { T $_ }) *> "lab/results/$out.log"; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE (killed or failed games; relaunch resumes)"; exit 1 } }
function Read1($a2, $file, $pat) {
    cmd /c "$py $sc $a2 > lab\results\$file 2>&1"
    $m = Select-String -Path "lab/results/$file" -Pattern $pat
    if ($m) { $m.Matches[0].Groups[1].Value.Trim() } else { "none" }
}
$V = @($V | ForEach-Object { $_.Split(",") } | Where-Object { $_ })
Log "screen start $($V -join ' ')"
Play "pat4_scan" "pat_scan" $V
$lead = Read1 "screen $($V -join ' ')" "pat4_screen.txt" "^SCREEN LEAD = (\S+)"
Log "screen -> $lead"
if ($lead -eq "none") { Log "daemon stop: no screen lead"; exit }
Play "pat4_d" "pat3_dev" @("cmb1_a5rl7", $lead)
$d = Read1 "dev $lead" "pat4_dev.txt" "^DEV LEAD = (\S+)"
Log "dev -> $d"
if ($d -eq "none") { Log "daemon stop: DEV FAIL"; exit }
Play "pat4_g" "pat3_gate" @("cmb1_a5rl7", $lead)
Play "pat4_id" "pat_id_cells" @($lead)
& $py lab/r2_tools/battery.py (T $lead) "batt_$lead" --workers $W *> "lab/results/batt_$lead.log"
$g = Read1 "gate $lead" "pat4_gate.txt" "^GATE VERDICT (\S+)"
Log "gate -> $g"
if ($g -ne "PASS") { Log "daemon stop: GATE FAIL"; exit }
Play "pat4_f2" "pat_fin2" @("cmb1_a5rl7", $lead)
Play "pat4_f1" "pat_f1_cells" @($lead)
$f = Read1 "final $lead" "pat4_final.txt" "^FINAL VERDICT (\S+)"
Log "final -> $f"
Log "daemon done"
