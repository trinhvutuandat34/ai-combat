# chain350 = NX2 daemon (lab/FINALS_PLAN.md 11-26 01:25 NX2) for the probe pick $L: DEV (nx_gb low + nx_ga broad)
# -> GATE (nx_f1 + nx_f2 + nx_id, battery) -> FINAL (nx2_f1 + nx2_f2). Base cmb1_a5rl7. Status lab/results/nx2_status.txt
param([string]$L, [int]$W = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/nx2_status.txt"
$sc = "lab/results/finals_scratch/nx2score.py"
$A = "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml"
$T = "my_agents/_sweep/finals/nx/$L.yaml"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
function Play($c) { & $py lab/league.py --out "lab/results/nx2r_$c.jsonl" --cells "lab/_chk/$c.txt" --fast --workers $W $A $T *> "lab/results/nx2r_$c.log"; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE on $c (relaunch resumes)"; exit 1 } }
function Read1($stage, $file, $pat) {
    cmd /c "$py $sc $stage $L > lab\results\$file 2>&1"
    $m = Select-String -Path "lab/results/$file" -Pattern $pat
    if ($m) { $m.Matches[0].Groups[1].Value.Trim() } else { "none" }
}
if (-not (Test-Path $T)) { Log "stop: no tree $T"; exit 1 }
Log "NX2 daemon start $L"
Play "nx_gb"
Play "nx_ga"
$d = Read1 "dev" "nx2_dev.txt" "^DEV VERDICT (\S+)"
Log "dev -> $d"
if ($d -ne "PASS") { Log "daemon stop: DEV FAIL"; exit }
Play "nx_f1"
Play "nx_f2"
Play "nx_id"
& $py lab/r2_tools/battery.py $T "batt_$L" --workers $W *> "lab/results/batt_$L.log"
$g = Read1 "gate" "nx2_gate.txt" "^GATE VERDICT (\S+)"
Log "gate -> $g"
if ($g -ne "PASS") { Log "daemon stop: GATE FAIL"; exit }
Play "nx2_f1"
Play "nx2_f2"
$f = Read1 "final" "nx2_final.txt" "^FINAL VERDICT (\S+)"
Log "final -> $f"
Log "daemon done"
