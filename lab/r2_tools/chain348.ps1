# chain348 = NX daemon (lab/FINALS_PLAN.md 11-25 NX): DEV (d1 / d2, base + 2 cands) -> GATE (ga / gb / id base + lead,
# battery) -> FINAL (f1 / f2 base + lead). Status lab/results/nx_status.txt
param([int]$W = 7)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/nx_status.txt"
$sc = "lab/results/finals_scratch/nxscore.py"
$base = "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
function T($n) { "my_agents/_sweep/finals/nx/$n.yaml" }
function Play($c, $trees) { & $py lab/league.py --out "lab/results/nx_$c.jsonl" --cells "lab/_chk/nx_$c.txt" --fast --workers $W @trees *> "lab/results/nx_$c.log"; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE on $c (relaunch resumes)"; exit 1 } }
function Read1($a2, $file, $pat) {
    cmd /c "$py $sc $a2 > lab\results\$file 2>&1"
    $m = Select-String -Path "lab/results/$file" -Pattern $pat
    if ($m) { $m.Matches[0].Groups[1].Value.Trim() } else { "none" }
}
Log "NX daemon start"
Play "d1" @($base, (T "nx_a0"), (T "nx_a0g"))
Play "d2" @($base, (T "nx_a0"), (T "nx_a0g"))
$L = Read1 "dev" "nx_dev.txt" "^DEV LEAD (\S+)"
Log "dev -> $L"
if ($L -eq "none") { Log "daemon stop: DEV no lead"; exit }
Play "ga" @($base, (T $L))
Play "gb" @($base, (T $L))
Play "id" @($base, (T $L))
& $py lab/r2_tools/battery.py (T $L) "batt_$L" --workers $W *> "lab/results/batt_$L.log"
$g = Read1 "gate $L" "nx_gate.txt" "^GATE VERDICT (\S+)"
Log "gate -> $g"
if ($g -ne "PASS") { Log "daemon stop: GATE FAIL"; exit }
Play "f1" @($base, (T $L))
Play "f2" @($base, (T $L))
$f = Read1 "final $L" "nx_final.txt" "^FINAL VERDICT (\S+)"
Log "final -> $f"
Log "daemon done"
