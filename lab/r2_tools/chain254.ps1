# Finals butterfly post-merge DEV (lab/FINALS_PLAN.md 11-19): c57_nostab + pm_* variants (lab/r2_tools/mk_pm.py), butterfly
# both sides, lab/_chk/pd_opps.txt (42) x lab/_chk/pm_dev.txt (4 fresh seeds, random 20261120), --fast.
# Log lab/results/pm_dev.log ; marker lab/results/pm_dev.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$d = "my_agents/_sweep/finals"
"pm_dev start $(Get-Date) workers $Workers" | Add-Content lab/results/pm_dev.log
& $py lab/league.py --scenario butterfly --both --fast --opps lab/_chk/pd_opps.txt --seeds lab/_chk/pm_dev.txt --workers $Workers --out lab/results/pm_dev.jsonl "$d/c57_nostab.yaml" "$d/pm/pm_d3.yaml" "$d/pm/pm_d5.yaml" "$d/pm/pm_a3.yaml" "$d/pm/pm_d3c.yaml" *> lab/results/pm_dev_g.log
$rc = $LASTEXITCODE
"pm_dev done $(Get-Date) exit $rc" | Add-Content lab/results/pm_dev.log
"exit $rc" | Out-File -Encoding ascii lab/results/pm_dev.done
