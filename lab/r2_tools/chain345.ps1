# chain345 = P1B closed-loop daemon (lab/FINALS_PLAN.md 11-25 15:35 H1 + 15:40 cells): DEV (p1b_ga / p1b_gb, base + lead)
# -> GATE (p1b_id both trees + battery) -> FINAL (p1b_f3 / p1b_fb, base + lead). league.py --fast. Status p1b_status.txt
param([Parameter(Mandatory)][string]$L, [int]$W = 3)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/p1b_status.txt"
$sc = "lab/results/finals_scratch/p1bscore.py"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
function T($n) { if ($n -eq "cmb1_a5rl7") { "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml" } else { "my_agents/_sweep/finals/p1b/$n.yaml" } }
function Play($out, $cells, $names) { & $py lab/league.py --out "lab/results/$out.jsonl" --cells "lab/_chk/$cells.txt" --fast --workers $W @($names | ForEach-Object { T $_ }) *> "lab/results/$out.log"; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE (killed or failed games; relaunch resumes)"; exit 1 } }
function Read1($a2, $file, $pat) {
    cmd /c "$py $sc $a2 > lab\results\$file 2>&1"
    $m = Select-String -Path "lab/results/$file" -Pattern $pat
    if ($m) { $m.Matches[0].Groups[1].Value.Trim() } else { "none" }
}
$B = @("cmb1_a5rl7", $L)
Log "P1B daemon start $L"
Play "p1b_ga" "aim1_ga" $B
Play "p1b_gb" "aim1_gb" $B
$d = Read1 "dev $L" "p1b_dev.txt" "^DEV VERDICT (\S+)"
Log "dev -> $d"
if ($d -ne "PASS") { Log "daemon stop: DEV FAIL"; exit }
Play "p1b_id" "aim1_id" $B
& $py lab/r2_tools/battery.py (T $L) "batt_$L" --workers $W *> "lab/results/batt_$L.log"
$g = Read1 "gate $L" "p1b_gate.txt" "^GATE VERDICT (\S+)"
Log "gate -> $g"
if ($g -ne "PASS") { Log "daemon stop: GATE FAIL"; exit }
Play "p1b_f3" "aim1_f3" $B
Play "p1b_fb" "bfa_gate" $B
$f = Read1 "final $L" "p1b_final.txt" "^FINAL VERDICT (\S+)"
Log "final -> $f"
Log "daemon done"
