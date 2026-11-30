# chain343 = FAX2p daemon (lab/FINALS_PLAN.md 11-25 07:16 FAX2p): SCREEN (args = variants other than fx2_pa on fax_sp ->
# fx2_sp; fx2_pa rows = fax_fa rows) -> DEV (fx2_dp on fax_dp) -> GATE (fx2_gp on fax_gp) -> FINAL (fx2_fp on fax_fp) ->
# ID (fx2_id on fax_id) + battery. league.py --fast, 4 workers. Status lab/results/fx2_status.txt
param([Parameter(Mandatory)][string[]]$V)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/fx2_status.txt"
$sc = "lab/results/finals_scratch/fx2score.py"
$W = 4
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
function T($n) { if ($n -eq "cmb1_a5rl7") { "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml" } else { "my_agents/_sweep/finals/fx2/$n.yaml" } }
function Play($out, $cells, $names) { & $py lab/league.py --out "lab/results/$out.jsonl" --cells "lab/_chk/$cells.txt" --fast --workers $W @($names | ForEach-Object { T $_ }) *> "lab/results/$out.log"; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE (killed or failed games; relaunch resumes)"; exit 1 } }
function Read1($a2, $file, $pat) {
    cmd /c "$py $sc $a2 > lab\results\$file 2>&1"
    $m = Select-String -Path "lab/results/$file" -Pattern $pat
    if ($m) { $m.Matches[0].Groups[1].Value.Trim() } else { "none" }
}
$V = @($V | ForEach-Object { $_.Split(",") } | Where-Object { $_ })
Log "screen start fx2_pa $($V -join ' ')"
Play "fx2_sp" "fax_sp" $V
$lead = Read1 "screen fx2_pa $($V -join ' ')" "fx2_screen.txt" "^SCREEN LEAD = (\S+)"
Log "screen -> $lead"
if ($lead -eq "none") { Log "daemon stop: no screen lead"; exit }
Play "fx2_dp" "fax_dp" @("cmb1_a5rl7", $lead)
$d = Read1 "dev $lead" "fx2_dev.txt" "^DEV LEAD = (\S+)"
Log "dev -> $d"
if ($d -eq "none") { Log "daemon stop: DEV FAIL"; exit }
Play "fx2_gp" "fax_gp" @("cmb1_a5rl7", $lead)
$g = Read1 "gate $lead" "fx2_gate.txt" "^GATE VERDICT (\S+)"
Log "gate -> $g"
if ($g -ne "PASS") { Log "daemon stop: GATE FAIL"; exit }
Play "fx2_fp" "fax_fp" @("cmb1_a5rl7", $lead)
$f = Read1 "final $lead" "fx2_final.txt" "^FINAL VERDICT (\S+)"
Log "final -> $f"
if ($f -ne "PASS") { Log "daemon stop: FINAL FAIL"; exit }
Play "fx2_id" "fax_id" @($lead)
& $py lab/r2_tools/battery.py (T $lead) "batt_$lead" --workers $W *> "lab/results/batt_$lead.log"
$i = Read1 "idb $lead" "fx2_idb.txt" "^IDB VERDICT (\S+)"
Log "idb -> $i"
Log "daemon done"
