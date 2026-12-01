# chain358 = XB2 DEV + GATE daemon (lab/FINALS_PLAN.md 11-26 XB2). blo_15 + xb_ld10 on DEV xb2_dlow (a25) + xb2_dmir
# (m25) + xb2_dlong (f3n_neu long cells > 145 s) -> xb2score.py dev; if PASS: GATE xb2_glow (a26) + xb2_gmir (m26) +
# xb2_gnxf1 (nx2r_nx_f1 long) + xb2_gbroad (nx_ga / nx_f2 / nx2_f2 long) + xb2_gid (nx_id) + battery -> xb2score.py
# gate. Status lab/results/xb2_status.txt
param([string]$Cand = "xb_ld10", [int]$Tmin = 145, [int]$W = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/xb2_status.txt"
$LC = "lab/results/finals_scratch/longcells.py"
$T2 = @("my_agents/_checkpoints/blo_15.yaml", "my_agents/_sweep/finals/xb/$Cand.yaml")
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
function Play($out, $cells) { & $py lab/league.py --out "lab/results/$out.jsonl" --cells "lab/_chk/$cells.txt" --fast --workers $W @T2 *> "lab/results/$out.log"; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE on $out (relaunch resumes)"; exit 1 }; Log "played $out" }
Log "XB2 DEV start: $Cand Tmin $Tmin"
& $py $LC $Tmin lab/_chk/xb_dlong.txt lab/results/f3n_neu.jsonl *> $null
Play "xb2_dlow" "xb2_dlow"
Play "xb2_dmir" "xb_dmir"
Play "xb2_dlong" "xb_dlong"
cmd /c "$py lab/results/finals_scratch/xb2score.py dev $Cand > lab\results\xb2_dev.txt 2>&1"
$m = Select-String -Path "lab/results/xb2_dev.txt" -Pattern "^XB2 DEV PASS"
Log "dev -> $(if ($m) { 'PASS' } else { 'FAIL' })"
if (-not $m) { Log "daemon done (dev fail)"; exit 0 }
& $py $LC $Tmin lab/_chk/xb_glow.txt lab/results/nx2r_nx_f1.jsonl *> $null
& $py $LC $Tmin lab/_chk/xb_gbroad.txt lab/results/nx2r_nx_ga.jsonl lab/results/nx2r_nx_f2.jsonl lab/results/nx2r_nx2_f2.jsonl *> $null
Play "xb2_glow" "xb2_glow"
Play "xb2_gmir" "xb_gmir"
Play "xb2_gnxf1" "xb_glow"
Play "xb2_gbroad" "xb_gbroad"
Play "xb2_gid" "nx_id"
& $py lab/r2_tools/battery.py $T2[1] "batt_$Cand" --workers $W *> "lab/results/batt_$Cand.log"
Log "battery batt_$Cand exit $LASTEXITCODE"
cmd /c "$py lab/results/finals_scratch/xb2score.py gate $Cand > lab\results\xb2_gate.txt 2>&1"
$g = Select-String -Path "lab/results/xb2_gate.txt" -Pattern "^XB2 GATE (\S+)"
Log "gate -> $(if ($g) { $g.Matches[0].Groups[1].Value } else { 'none' })"
Log "daemon done"
