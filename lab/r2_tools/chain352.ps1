# chain352 = FINAL3 daemon (lab/FINALS_PLAN.md 11-26 05:15 FINAL3): fz_p1patnx vs cmb1_a5rl7 on fin6 + fin7
# (f3_neu 416, f3_bf 416, f3_pa 208, both trees) -> f3score.py. Status lab/results/f3_status.txt
param([int]$W = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/f3_status.txt"
$A = "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml"
$T = "my_agents/_sweep/finals/combo/fz_p1patnx.yaml"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
function Play($c) { & $py lab/league.py --out "lab/results/$c.jsonl" --cells "lab/_chk/$c.txt" --fast --workers $W $A $T *> "lab/results/$c.log"; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE on $c (relaunch resumes)"; exit 1 }; Log "played $c" }
Log "FINAL3 daemon start"
foreach ($c in @("f3_bf", "f3_pa", "f3_neu")) { Play $c }
cmd /c "$py lab/results/finals_scratch/f3score.py > lab\results\f3_read.txt 2>&1"
$m = Select-String -Path "lab/results/f3_read.txt" -Pattern "^FINAL3 VERDICT (\S+)"
$v = if ($m) { $m.Matches[0].Groups[1].Value.Trim() } else { "none" }
Log "final3 -> $v"
Log "daemon done"
