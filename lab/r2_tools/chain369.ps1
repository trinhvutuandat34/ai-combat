# chain369 = SPDR FINAL as INFO only (lab/FINALS_PLAN.md 11-27 23:5x): disclosed, after the SPDR GATE FAIL; for the
# user's override decision on spd_v260. fin10 generated + cells -> FINAL fin10 + a26 -> spdrscore.py final.
# Status lab/results/spdr_info_status.txt
param([int]$W = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/spdr_info_status.txt"
$SC = "lab/results/finals_scratch/spdrscore.py"
$lead = "spd_v260"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
$T2 = @("my_agents/_checkpoints/blo_15.yaml", "my_agents/_sweep/finals/spd/$lead.yaml")
function Play($out, $cells) { & $py lab/league.py --out "lab/results/$out.jsonl" --cells "lab/_chk/$cells.txt" --fast --workers $W @T2 *> "lab/results/$out.log"; if ($LASTEXITCODE -ne 0) { Log "stop: league exit $LASTEXITCODE on $out (relaunch resumes)"; exit 1 }; Log "played $out" }
Log "SPDR-INFO start $lead"
& $py lab/r2_tools/mk_newcells.py lab/_chk/pln_f_f10.txt 11297 1 neutral_duel lab/archetypes/fin10.txt *> $null
Log "fin10 generated, cells drawn"
Play "spd_f_f10" "pln_f_f10"
Play "spd_f_a26" "pln_f_a26"
cmd /c "$py $SC final $lead > lab\results\spdr_final.txt 2>&1"
$f = Select-String -Path "lab/results/spdr_final.txt" -Pattern "^SPDR FINAL (\S+)"
Log "final -> $(if ($f) { $f.Matches[0].Groups[1].Value } else { 'none' })"
Log "daemon done"
