# Finals butterfly side measurement (lab/FINALS_PLAN.md 11-18, user "Butterfly red side"): c57_nostab (== c54 in
# butterfly) on full vbroad7 (166) x lab/_chk/bf_meas.txt (4 fresh seeds) x both sides, --fast. No tree change.
# Log lab/results/bf_meas.log ; marker lab/results/bf_meas.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
"bf_meas start $(Get-Date) workers $Workers" | Add-Content lab/results/bf_meas.log
& $py lab/league.py --scenario butterfly --both --fast --opps lab/archetypes/vbroad7.txt --seeds lab/_chk/bf_meas.txt --workers $Workers --out lab/results/bf_meas.jsonl my_agents/_sweep/finals/c57_nostab.yaml *> lab/results/bf_meas_l.log
$rc = $LASTEXITCODE
"bf_meas done $(Get-Date) exit $rc" | Add-Content lab/results/bf_meas.log
"exit $rc" | Out-File -Encoding ascii lab/results/bf_meas.done
