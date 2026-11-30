# chain368 = PMS probe -> LEAD -> DEV -> GATE -> FINAL daemon (lab/FINALS_PLAN.md 11-27 22:2x PMS).
# scorer lab/results/finals_scratch/pmsscore.py. Status lab/results/pms_status.txt
param([int]$W = 10)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/pms_status.txt"
$SC = "lab/results/finals_scratch/pmsscore.py"
$B = "my_agents/_checkpoints/blo_15.yaml"
$P = "my_agents/_sweep/finals/pms"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
function Join-Cells($out, $files) { ($files | ForEach-Object { Get-Content "lab/_chk/$_.txt" | Where-Object { $_ -notmatch '^#' } }) | Set-Content -Encoding ascii "lab/_chk/$out.txt" }
function Play($out, $cells, $trees) { & $py lab/league.py --out "lab/results/$out.jsonl" --cells "lab/_chk/$cells.txt" --fast --workers $W @trees *> "lab/results/$out.log"; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE on $out (relaunch resumes)"; exit 1 }; Log "played $out" }
Log "PMS start"
$V = @("pms_a30", "pms_a30n60", "pms_a30op", "pms_a15op")
Play "pms_probe" "pms_probe" (@($B) + ($V | ForEach-Object { "$P/$_.yaml" }))
cmd /c "$py $SC probe $($V -join ' ') > lab\results\pms_probe_score.txt 2>&1"
$m = Select-String -Path "lab/results/pms_probe_score.txt" -Pattern '^PMS PROBE LEAD (\S+)'
$Lead = $m.Matches[0].Groups[1].Value
Log "probe lead -> $Lead"
if ($Lead -eq "none" -or -not $Lead) { Log "daemon done (no probe qualifier)"; exit 0 }
$T2 = @($B, "$P/$Lead.yaml")
function Verdict($mode, $pat) { cmd /c "$py $SC $mode $Lead > lab\results\pms_$($mode)_$($Lead).txt 2>&1"; return (Select-String -Path "lab/results/pms_$($mode)_$($Lead).txt" -Pattern $pat -Quiet) }
# DEV cells = the UPA DEV cells; blo_15 rows already exist there (upa_dev.jsonl) -> seed them
if (-not (Test-Path "lab/results/pms_dev.jsonl")) {
    Get-Content "lab/results/upa_dev.jsonl" | Where-Object { $_ -match '"cand": "my_agents/_checkpoints/blo_15.yaml"' } | Set-Content -Encoding ascii "lab/results/pms_dev.jsonl"
}
Play "pms_dev" "upa_dev" $T2
$ok = Verdict "dev" "^PMS DEV PASS"
Log "dev -> $(if ($ok) { 'PASS' } else { 'FAIL' })"
if (-not $ok) { Log "daemon done (dev fail)"; exit 0 }
Join-Cells "upa_gate" @("hh_g_hh5", "hh_g_mx11", "hh_g_rf11", "hh_g_sa3", "hh_g_fast", "upa_g_mx11f", "upa_g_sa3f")
Play "pms_gate" "upa_gate" $T2
Play "pms_g_id" "nx_id" $T2
& $py lab/r2_tools/battery.py $T2[1] "batt_$Lead" --workers $W *> "lab/results/batt_$Lead.log"
Log "battery batt_$Lead exit $LASTEXITCODE"
$ok = Verdict "gate" "^PMS GATE PASS"
Log "gate -> $(if ($ok) { 'PASS' } else { 'FAIL' })"
if (-not $ok) { Log "daemon done (gate fail)"; exit 0 }
Join-Cells "upa_final" @("hh_f_hh6", "hh_f_mx9", "hh_f_mut12", "hh_f_adv12", "hh_f_rf12", "upa_f_mx9f", "upa_f_rf12f")
Play "pms_final" "upa_final" $T2
$ok = Verdict "final" "^PMS FINAL CONFIRMS"
Log "final -> $(if ($ok) { 'CONFIRMS' } else { 'FAILS' })"
Log "daemon done"
