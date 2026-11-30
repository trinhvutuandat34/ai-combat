# chain363 = SPD DEV -> GATE -> FINAL daemon (lab/FINALS_PLAN.md 11-27 11:3x SPD DEV / GATE / FINAL = PLN's cells and
# rules). Waits for the probe (chain362), takes the registered probe LEAD (spdscore.py probe), then blo_15 + LEAD.
# Status lab/results/spd_status.txt
param([int]$W = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/spd_status.txt"
$SC = "lab/results/finals_scratch/spdscore.py"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
while (-not ((Test-Path $st) -and (Select-String -Path $st -Pattern "^spd probe exit 0 " -Quiet))) { Start-Sleep -Seconds 30 }
cmd /c "$py $SC probe > lab\results\spd_probe.txt 2>&1"
$m = Select-String -Path "lab/results/spd_probe.txt" -Pattern "^SPD PROBE LEAD (\S+)"
$lead = if ($m) { $m.Matches[0].Groups[1].Value.Trim() } else { "none" }
Log "probe lead -> $lead"
if ($lead -eq "none") { Log "daemon done (no lead)"; exit 0 }
$T2 = @("my_agents/_checkpoints/blo_15.yaml", "my_agents/_sweep/finals/spd/$lead.yaml")
function Play($out, $cells) { & $py lab/league.py --out "lab/results/$out.jsonl" --cells "lab/_chk/$cells.txt" --fast --workers $W @T2 *> "lab/results/$out.log"; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE on $out (relaunch resumes)"; exit 1 }; Log "played $out" }
Play "spd_d_p2" "pln_d_p2"
Play "spd_d_sa2" "pln_d_sa2"
cmd /c "$py $SC dev $lead > lab\results\spd_dev.txt 2>&1"
$ok = Select-String -Path "lab/results/spd_dev.txt" -Pattern "^SPD DEV PASS" -Quiet
Log "dev -> $(if ($ok) { 'PASS' } else { 'FAIL' })"
if (-not $ok) { Log "daemon done (dev fail)"; exit 0 }
Play "spd_g_f9" "pln_g_f9"
Play "spd_g_sa3" "pln_g_sa3"
Play "spd_g_m26" "pln_g_m26"
Play "spd_g_un" "pln_g_un"
Play "spd_g_id" "nx_id"
& $py lab/r2_tools/battery.py $T2[1] "batt_$lead" --workers $W *> "lab/results/batt_$lead.log"
Log "battery batt_$lead exit $LASTEXITCODE"
cmd /c "$py $SC gate $lead > lab\results\spd_gate.txt 2>&1"
$ok = Select-String -Path "lab/results/spd_gate.txt" -Pattern "^SPD GATE PASS" -Quiet
Log "gate -> $(if ($ok) { 'PASS' } else { 'FAIL' })"
if (-not $ok) { Log "daemon done (gate fail)"; exit 0 }
& "D:\Git\usr\bin\bash.exe" lab/results/finals_scratch/pln_final_prep.sh *> lab/results/spd_final_prep.log
if ($LASTEXITCODE -ne 0) { Log "stop: fin10 prep exit $LASTEXITCODE"; exit 1 }
& $py lab/r2_tools/mk_newcells.py lab/_chk/pln_f_f10.txt 11297 1 neutral_duel lab/archetypes/fin10.txt *> $null
Log "fin10 generated, cells drawn"
Play "spd_f_f10" "pln_f_f10"
Play "spd_f_a26" "pln_f_a26"
cmd /c "$py $SC final $lead > lab\results\spd_final.txt 2>&1"
$f = Select-String -Path "lab/results/spd_final.txt" -Pattern "^SPD FINAL (\S+)"
Log "final -> $(if ($f) { $f.Matches[0].Groups[1].Value } else { 'none' })"
Log "daemon done"
