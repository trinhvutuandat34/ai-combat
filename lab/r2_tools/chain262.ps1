# Finals neutral low-band sanctuary probe (lab/FINALS_PLAN.md 11-20 12:40, R2b): lf15 / lf18 / lvl30 vs dk_t15 / c57 on
# lab/_chk/lf_probe_opps.txt x dk_dev (rows already in lab/results/dk_probe.jsonl are reused). Marker lab/results/lf_probe.done
param([int]$Workers = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$d = "my_agents/_sweep/finals/dk"
"lf probe start $(Get-Date)" | Add-Content lab/results/dk.log
& $py lab/league.py --scenario neutral_duel --both --fast --opps lab/_chk/lf_probe_opps.txt --seeds lab/_chk/dk_dev.txt --workers $Workers --out lab/results/dk_probe.jsonl my_agents/_sweep/finals/c57_nostab.yaml $d/dk_t15.yaml $d/lf15.yaml $d/lf18.yaml $d/lvl30.yaml *> lab/results/lf_p.log
$rc = $LASTEXITCODE
"lf probe done $(Get-Date) exit $rc" | Add-Content lab/results/dk.log
"exit $rc" | Out-File -Encoding ascii lab/results/lf_probe.done
