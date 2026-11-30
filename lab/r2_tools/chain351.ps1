# chain351 = NX2R daemon (lab/FINALS_PLAN.md 11-26 02:27 NX2R) for nx2_b100: lab non-inferiority (a) nx_ga, (b) nx_f1 +
# nx2_f1, (c) nx_f2 + nx2_f2, (d) nx_id + battery -> nx2score.py rgate. Base cmb1_a5rl7. Replaces chain350 (whose DEV
# failed by its rule: no headroom); nx_ga resumes from chain350's rows. Status lab/results/nx2_status.txt
param([string]$L = "nx2_b100", [int]$W = 6)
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
if (-not (Test-Path $T)) { Log "stop: no tree $T"; exit 1 }
Log "NX2R daemon start $L"
foreach ($c in @("nx_ga", "nx_f1", "nx2_f1", "nx_f2", "nx2_f2", "nx_id")) { Play $c }
& $py lab/r2_tools/battery.py $T "batt_$L" --workers $W *> "lab/results/batt_$L.log"
cmd /c "$py $sc rgate $L > lab\results\nx2_rgate.txt 2>&1"
$m = Select-String -Path "lab/results/nx2_rgate.txt" -Pattern "^RGATE VERDICT (\S+)"
$g = if ($m) { $m.Matches[0].Groups[1].Value.Trim() } else { "none" }
Log "rgate -> $g"
Log "daemon done"
