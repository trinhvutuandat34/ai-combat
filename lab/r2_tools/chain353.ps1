# chain353 = P1L DEV + GATE daemon (lab/FINALS_PLAN.md 11-26 09:0x P1L). DEV: nx2_b100 + candidates on p1l_dsa / p1l_dgen
# -> p1lscore.py dev -> LEAD; GATE: nx2_b100 + LEAD on p1l_gsa / p1l_ggen -> p1lscore.py gate. Status lab/results/p1l_status.txt
param([string[]]$Cands, [int]$W = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/p1l_status.txt"
$B = "my_agents/_sweep/finals/nx/nx2_b100.yaml"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
function Play($c, $trees) { & $py lab/league.py --out "lab/results/$c.jsonl" --cells "lab/_chk/$c.txt" --fast --workers $W @trees *> "lab/results/$c.log"; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE on $c (relaunch resumes)"; exit 1 }; Log "played $c" }
$Cands = @($Cands | ForEach-Object { $_ -split "," } | Where-Object { $_ }); $T = @($B) + ($Cands | ForEach-Object { "my_agents/_sweep/finals/p1l/$_.yaml" })
Log "P1L DEV start: $($Cands -join ' ')"
foreach ($c in @("p1l_dsa", "p1l_dgen")) { Play $c $T }
cmd /c "$py lab/results/finals_scratch/p1lscore.py dev > lab\results\p1l_dev.txt 2>&1"
$m = Select-String -Path "lab/results/p1l_dev.txt" -Pattern "^P1L DEV LEAD (\S+)"
$lead = if ($m) { $m.Matches[0].Groups[1].Value.Trim() } else { "none" }
Log "dev lead -> $lead"
if ($lead -eq "none") { Log "daemon done (no lead)"; exit 0 }
$T2 = @($B, "my_agents/_sweep/finals/p1l/$lead.yaml")
foreach ($c in @("p1l_gsa", "p1l_ggen")) { Play $c $T2 }
cmd /c "$py lab/results/finals_scratch/p1lscore.py gate $lead > lab\results\p1l_gate.txt 2>&1"
$g = Select-String -Path "lab/results/p1l_gate.txt" -Pattern "^P1L GATE VERDICT (\S+)"
Log "gate -> $(if ($g) { $g.Matches[0].Groups[1].Value } else { 'none' })"
Log "daemon done"
