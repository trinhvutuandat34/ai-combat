# chain357 = XB DEV + GATE daemon (lab/FINALS_PLAN.md 11-26 21:3x XB VALIDATION RULES). DEV: blo_15 + candidates on
# xb_dmir (m25 mirror-variant pool) + xb_dlong (f3n_neu long cells > Tmin) -> xbscore.py dev -> LEAD; GATE: blo_15 +
# LEAD on xb_gmir (m26) + xb_glow (nx2r_nx_f1 long cells) + xb_gbroad (nx_ga + nx_f2 + nx2_f2 long cells) + xb_gid
# (nx_id identity) + battery -> xbscore.py gate. Status lab/results/xb_status.txt
param([string[]]$Cands, [int]$Tmin = 145, [int]$W = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/xb_status.txt"
$B = "my_agents/_checkpoints/blo_15.yaml"
$LC = "lab/results/finals_scratch/longcells.py"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
function Play($out, $cells, $trees) { & $py lab/league.py --out "lab/results/$out.jsonl" --cells "lab/_chk/$cells.txt" --fast --workers $W @trees *> "lab/results/$out.log"; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE on $out (relaunch resumes)"; exit 1 }; Log "played $out" }
$Cands = @($Cands | ForEach-Object { $_ -split "," } | Where-Object { $_ })
$T = @($B) + ($Cands | ForEach-Object { "my_agents/_sweep/finals/xb/$_.yaml" })
Log "XB DEV start: $($Cands -join ' ') Tmin $Tmin"
& $py $LC $Tmin lab/_chk/xb_dlong.txt lab/results/f3n_neu.jsonl *> $null
Play "xb_dmir" "xb_dmir" $T
Play "xb_dlong" "xb_dlong" $T
cmd /c "$py lab/results/finals_scratch/xbscore.py dev > lab\results\xb_dev.txt 2>&1"
$m = Select-String -Path "lab/results/xb_dev.txt" -Pattern "^XB DEV LEAD (\S+)"
$lead = if ($m) { $m.Matches[0].Groups[1].Value.Trim() } else { "none" }
Log "dev lead -> $lead"
if ($lead -eq "none") { Log "daemon done (no lead)"; exit 0 }
$C = "my_agents/_sweep/finals/xb/$lead.yaml"
$T2 = @($B, $C)
& $py $LC $Tmin lab/_chk/xb_glow.txt lab/results/nx2r_nx_f1.jsonl *> $null
& $py $LC $Tmin lab/_chk/xb_gbroad.txt lab/results/nx2r_nx_ga.jsonl lab/results/nx2r_nx_f2.jsonl lab/results/nx2r_nx2_f2.jsonl *> $null
Play "xb_gmir" "xb_gmir" $T2
Play "xb_glow" "xb_glow" $T2
Play "xb_gbroad" "xb_gbroad" $T2
Play "xb_gid" "nx_id" $T2
& $py lab/r2_tools/battery.py $C "batt_$lead" --workers $W *> "lab/results/batt_$lead.log"
Log "battery batt_$lead exit $LASTEXITCODE"
cmd /c "$py lab/results/finals_scratch/xbscore.py gate > lab\results\xb_gate.txt 2>&1"
$g = Select-String -Path "lab/results/xb_gate.txt" -Pattern "^XB GATE VERDICT (.+)$"
Log "gate -> $(if ($g) { $g.Matches[0].Groups[1].Value } else { 'none' })"
Log "daemon done"
