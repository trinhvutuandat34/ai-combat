# chain356 = BLO FINAL daemon (lab/FINALS_PLAN.md 11-26 BLO FINAL). fin9 + a24 pools and cells must exist
# (blo_final_prep.sh, blo_fcells.py). Plays nx2_b100 + LEAD on blo_fbf (fin9 bf 416) and blo_flow (a24 low 128)
# -> bloscore.py final. Status lab/results/blo_status.txt
param([string]$Lead, [int]$W = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/blo_status.txt"
$B = "my_agents/_sweep/finals/nx/nx2_b100.yaml"
$C = "my_agents/_sweep/finals/blo/$Lead.yaml"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
function Play($out, $trees) { & $py lab/league.py --out "lab/results/$out.jsonl" --cells "lab/_chk/$out.txt" --fast --workers $W @trees *> "lab/results/$out.log"; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE on $out (relaunch resumes)"; exit 1 }; Log "played $out" }
Log "BLO FINAL start: $Lead"
Play "blo_flow" @($B, $C)
Play "blo_fbf" @($B, $C)
cmd /c "$py lab/results/finals_scratch/bloscore.py final $Lead > lab\results\blo_final.txt 2>&1"
$g = Select-String -Path "lab/results/blo_final.txt" -Pattern "^BLO FINAL VERDICT (\S+)"
Log "final -> $(if ($g) { $g.Matches[0].Groups[1].Value } else { 'none' })"
Log "daemon done"
