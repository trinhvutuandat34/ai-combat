# chain367 = UPA DEV -> GATE -> FINAL daemon (lab/FINALS_PLAN.md 11-27 20:58 UPA). blo_15 + lead on the registered
# cells; scorer lab/results/finals_scratch/upascore.py. Status lab/results/upa_status.txt
param([string]$Lead, [int]$W = 8, [string]$Dir = "upa")
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/upa_status.txt"
$SC = "lab/results/finals_scratch/upascore.py"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
$T2 = @("my_agents/_checkpoints/blo_15.yaml", "my_agents/_sweep/finals/$Dir/$Lead.yaml")
function Join-Cells($out, $files) { ($files | ForEach-Object { Get-Content "lab/_chk/$_.txt" | Where-Object { $_ -notmatch '^#' } }) | Set-Content -Encoding ascii "lab/_chk/$out.txt" }
function Play($out, $cells) { & $py lab/league.py --out "lab/results/$out.jsonl" --cells "lab/_chk/$cells.txt" --fast --workers $W @T2 *> "lab/results/$out.log"; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE on $out (relaunch resumes)"; exit 1 }; Log "played $out" }
function Verdict($mode, $pat) { cmd /c "$py $SC $mode $Lead > lab\results\upa_$($mode)_$($Lead).txt 2>&1"; return (Select-String -Path "lab/results/upa_$($mode)_$($Lead).txt" -Pattern $pat -Quiet) }
Log "UPA start $Lead"
# DEV: the HH DEV slow cells already hold blo_15 rows (same tree hash) -> seed them so league skips the base there
if (-not (Test-Path "lab/results/upa_dev.jsonl")) {
    Get-Content "lab/results/hh_dev.jsonl" | Where-Object { $_ -match '"cand": "my_agents/_checkpoints/blo_15.yaml"' } | Set-Content -Encoding ascii "lab/results/upa_dev.jsonl"
}
Join-Cells "upa_dev" @("hh_d_hh4", "hh_d_mx12", "hh_d_mut11", "hh_d_adv11", "upa_d_mx12f", "upa_d_adv11f")
Play "upa_dev" "upa_dev"
$ok = Verdict "dev" "^UPA DEV PASS"
Log "dev -> $(if ($ok) { 'PASS' } else { 'FAIL' })"
if (-not $ok) { Log "daemon done (dev fail)"; exit 0 }
Join-Cells "upa_gate" @("hh_g_hh5", "hh_g_mx11", "hh_g_rf11", "hh_g_sa3", "hh_g_fast", "upa_g_mx11f", "upa_g_sa3f")
Play "upa_gate" "upa_gate"
Play "upa_g_id" "nx_id"
& $py lab/r2_tools/battery.py $T2[1] "batt_$Lead" --workers $W *> "lab/results/batt_$Lead.log"
Log "battery batt_$Lead exit $LASTEXITCODE"
$ok = Verdict "gate" "^UPA GATE PASS"
Log "gate -> $(if ($ok) { 'PASS' } else { 'FAIL' })"
if (-not $ok) { Log "daemon done (gate fail)"; exit 0 }
Join-Cells "upa_final" @("hh_f_hh6", "hh_f_mx9", "hh_f_mut12", "hh_f_adv12", "hh_f_rf12", "upa_f_mx9f", "upa_f_rf12f")
Play "upa_final" "upa_final"
$ok = Verdict "final" "^UPA FINAL CONFIRMS"
Log "final -> $(if ($ok) { 'CONFIRMS' } else { 'FAILS' })"
Log "daemon done"
