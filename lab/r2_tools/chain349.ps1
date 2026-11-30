# chain349 = P9E daemon (lab/FINALS_PLAN.md 11-25 P9E): DEV (d1 fin5 + d2 sa3; cmb1 + p1_h9np + 2 cands) -> GATE (fin6;
# cmb1 + p1_h9np + lead, battery) -> FINAL (fin7; cmb1 + p1_h9np + lead). Status lab/results/p9e_status.txt
param([int]$W = 2)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/p9e_status.txt"
$sc = "lab/results/finals_scratch/p9escore.py"
$A = "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
function T($n) { "my_agents/_sweep/finals/p1b/$n.yaml" }
function Play($c, $trees) { & $py lab/league.py --out "lab/results/$c.jsonl" --cells "lab/_chk/$c.txt" --fast --workers $W @trees *> "lab/results/$c.log"; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE on $c (relaunch resumes)"; exit 1 } }
function Read1($a2, $file, $pat) {
    cmd /c "$py $sc $a2 > lab\results\$file 2>&1"
    $m = Select-String -Path "lab/results/$file" -Pattern $pat
    if ($m) { $m.Matches[0].Groups[1].Value.Trim() } else { "none" }
}
Log "P9E daemon start"
Play "p9e_d1" @($A, (T "p1_h9np"), (T "p9e12"), (T "p9e10"))
Play "p9e_d2" @($A, (T "p1_h9np"), (T "p9e12"), (T "p9e10"))
$L = Read1 "dev" "p9e_dev.txt" "^DEV LEAD (\S+)"
Log "dev -> $L"
if ($L -eq "none") { Log "daemon stop: DEV no lead"; exit }
Play "p9e_g" @($A, (T "p1_h9np"), (T $L))
& $py lab/r2_tools/battery.py (T $L) "batt_$L" --workers $W *> "lab/results/batt_$L.log"
$g = Read1 "gate $L" "p9e_gate.txt" "^GATE VERDICT (\S+)"
Log "gate -> $g"
if ($g -ne "PASS") { Log "daemon stop: GATE FAIL"; exit }
Play "p9e_f" @($A, (T "p1_h9np"), (T $L))
$f = Read1 "final $L" "p9e_final.txt" "^FINAL VERDICT (\S+)"
Log "final -> $f"
Log "daemon done"
