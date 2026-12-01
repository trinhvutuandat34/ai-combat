# Finals perch-defence approach aim-above DEV screen (lab/FINALS_PLAN.md 11-18, user "Perch-def reversal pull"): pr_aa3
# (lab/r2_tools/mk_pr.py: approach_lead5 aim_above_ft 300 in pdef_mode only) vs c57_nostab, perch_offense RED side
# (= our perch defence), lab/_chk/pd_opps.txt (42) x lab/_chk/pr_dev.txt (6 fresh seeds), --fast.
#   -> lab/results/pr_dev.jsonl ; log lab/results/pr_dev.log ; marker lab/results/pr_dev.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "my_agents/_sweep/finals/pr/pr_aa3.yaml"
$b = "my_agents/_sweep/finals/c57_nostab.yaml"
"pr_dev start $(Get-Date) workers $Workers" | Add-Content lab/results/pr_dev.log
& $py lab/league.py --scenario perch_offense --side red --fast --opps lab/_chk/pd_opps.txt --seeds lab/_chk/pr_dev.txt --workers $Workers --out lab/results/pr_dev.jsonl $b $c *> lab/results/pr_dev_p.log
$rc = $LASTEXITCODE
"pr_dev done $(Get-Date) exit $rc" | Add-Content lab/results/pr_dev.log
"exit $rc" | Out-File -Encoding ascii lab/results/pr_dev.done
