# chain354 = P1L FINAL daemon (lab/FINALS_PLAN.md 11-26 P1L FINAL). fin8 pool + cells must exist (p1l_final_prep.sh,
# p1l_fcells.py). Plays nx2_b100 + LEAD on p1l_fbf (fin8 bf 416) and nx_id (60, identity), LEAD on f3_neu (416, vs the
# nx2_b100 rows of f3n_neu) -> p1lscore.py final. Status lab/results/p1l_status.txt
param([string]$Lead, [int]$W = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/p1l_status.txt"
$B = "my_agents/_sweep/finals/nx/nx2_b100.yaml"
$C = "my_agents/_sweep/finals/p1l/$Lead.yaml"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
function Play($out, $cells, $trees) { & $py lab/league.py --out "lab/results/$out.jsonl" --cells "lab/_chk/$cells.txt" --fast --workers $W @trees *> "lab/results/$out.log"; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE on $out (relaunch resumes)"; exit 1 }; Log "played $out" }
Log "P1L FINAL start: $Lead"
Play "p1l_fid" "nx_id" @($B, $C)
Play "p1l_fbf" "p1l_fbf" @($B, $C)
Play "p1l_fneu" "f3_neu" @($C)
cmd /c "$py lab/results/finals_scratch/p1lscore.py final $Lead > lab\results\p1l_final.txt 2>&1"
$g = Select-String -Path "lab/results/p1l_final.txt" -Pattern "^P1L FINAL VERDICT (\S+)"
Log "final -> $(if ($g) { $g.Matches[0].Groups[1].Value } else { 'none' })"
Log "daemon done"
