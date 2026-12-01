# chain355 = BLO DEV + GATE daemon (lab/FINALS_PLAN.md 11-26 BLO). DEV: nx2_b100 + candidates on blo_dlow / blo_dgen
# -> bloscore.py dev -> LEAD; GATE: nx2_b100 + LEAD on blo_glow / blo_ggen / nx_id (blo_gid), LEAD on f3_neu (blo_gneu,
# vs the nx2_b100 rows of f3n_neu) -> bloscore.py gate; then battery batt_<lead>. Status lab/results/blo_status.txt
param([string[]]$Cands, [int]$W = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/blo_status.txt"
$B = "my_agents/_sweep/finals/nx/nx2_b100.yaml"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
function Play($out, $cells, $trees) { & $py lab/league.py --out "lab/results/$out.jsonl" --cells "lab/_chk/$cells.txt" --fast --workers $W @trees *> "lab/results/$out.log"; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE on $out (relaunch resumes)"; exit 1 }; Log "played $out" }
$Cands = @($Cands | ForEach-Object { $_ -split "," } | Where-Object { $_ }); $T = @($B) + ($Cands | ForEach-Object { "my_agents/_sweep/finals/blo/$_.yaml" })
Log "BLO DEV start: $($Cands -join ' ')"
foreach ($x in @("blo_dlow", "blo_dgen")) { Play $x $x $T }
cmd /c "$py lab/results/finals_scratch/bloscore.py dev > lab\results\blo_dev.txt 2>&1"
$m = Select-String -Path "lab/results/blo_dev.txt" -Pattern "^BLO DEV LEAD (\S+)"
$lead = if ($m) { $m.Matches[0].Groups[1].Value.Trim() } else { "none" }
Log "dev lead -> $lead"
if ($lead -eq "none") { Log "daemon done (no lead)"; exit 0 }
$C = "my_agents/_sweep/finals/blo/$lead.yaml"
$T2 = @($B, $C)
foreach ($x in @("blo_glow", "blo_ggen")) { Play $x $x $T2 }
Play "blo_gid" "nx_id" $T2
Play "blo_gneu" "f3_neu" @($C)
cmd /c "$py lab/results/finals_scratch/bloscore.py gate $lead > lab\results\blo_gate.txt 2>&1"
$g = Select-String -Path "lab/results/blo_gate.txt" -Pattern "^BLO GATE VERDICT (\S+)"
Log "gate -> $(if ($g) { $g.Matches[0].Groups[1].Value } else { 'none' })"
& $py lab/r2_tools/battery.py $C "batt_$lead" --workers $W *> "lab/results/batt_$lead.log"
Log "battery batt_$lead exit $LASTEXITCODE"
Log "daemon done"
