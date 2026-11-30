# chain346 = P4c closed-loop daemon (lab/FINALS_PLAN.md 11-25 P4c): DEV (p4c_ga / p4c_gb, cand only: base rows are in
# p1b_ga / p1b_gb) -> GATE (p4c_f3 / p4c_fb cand only + battery) -> FINAL (p4c_f4, base + cand on fin4). Status p4c_status.txt
param([Parameter(Mandatory)][string]$B, [Parameter(Mandatory)][string]$C, [int]$W = 3)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/p4c_status.txt"
$sc = "lab/results/finals_scratch/p4cscore.py"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
function T($n) { if ($n -eq "cmb1_a5rl7") { "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml" } else { "my_agents/_sweep/finals/p1b/$n.yaml" } }
function Play($out, $cells, $names) { & $py lab/league.py --out "lab/results/$out.jsonl" --cells "lab/_chk/$cells.txt" --fast --workers $W @($names | ForEach-Object { T $_ }) *> "lab/results/$out.log"; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE (killed or failed games; relaunch resumes)"; exit 1 } }
function Read1($a2, $file, $pat) {
    cmd /c "$py $sc $a2 > lab\results\$file 2>&1"
    $m = Select-String -Path "lab/results/$file" -Pattern $pat
    if ($m) { $m.Matches[0].Groups[1].Value.Trim() } else { "none" }
}
Log "P4c daemon start base $B cand $C"
Play "p4c_ga" "aim1_ga" @($C)
Play "p4c_gb" "aim1_gb" @($C)
$d = Read1 "dev $B $C" "p4c_dev.txt" "^DEV VERDICT (\S+)"
Log "dev -> $d"
if ($d -ne "PASS") { Log "daemon stop: DEV FAIL"; exit }
Play "p4c_f3" "aim1_f3" @($C)
Play "p4c_fb" "bfa_gate" @($C)
& $py lab/r2_tools/battery.py (T $C) "batt_$C" --workers $W *> "lab/results/batt_$C.log"
$g = Read1 "gate $B $C" "p4c_gate.txt" "^GATE VERDICT (\S+)"
Log "gate -> $g"
if ($g -ne "PASS") { Log "daemon stop: GATE FAIL"; exit }
Play "p4c_f4" "p4c_f4" @($B, $C)
$f = Read1 "final $B $C" "p4c_final.txt" "^FINAL VERDICT (\S+)"
Log "final -> $f"
Log "daemon done"
