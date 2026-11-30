# Finals perch-defence dev screen round 2, break-aim dose (lab/FINALS_PLAN.md 11-17): c56_v15nl + perch-defence latch candidates
# (lab/r2_tools/mk_pd.py) as DEFENDER only (perch_offense --side red) on lab/_chk/pd_opps.txt (42) x pd_dev.txt (6), --fast.
# Log lab/results/pd_dev2.log ; marker lab/results/pd_dev2.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$d = "my_agents/_sweep/finals/pd"
$a = "my_agents/_sweep/finals/c56_v15nl.yaml", "$d/pd_brkm10.yaml", "$d/pd_brkm20.yaml", "$d/pd_brkm25.yaml"
"pd_dev2 start $(Get-Date) workers $Workers" | Add-Content lab/results/pd_dev2.log
& $py lab/league.py --scenario perch_offense --side red --fast --opps lab/_chk/pd_opps.txt --seeds lab/_chk/pd_dev.txt --workers $Workers --out lab/results/pd_dev.jsonl @a *> lab/results/pd_dev2_l.log
$rc = $LASTEXITCODE
"pd_dev2 done $(Get-Date) exit $rc" | Add-Content lab/results/pd_dev2.log
"exit $rc" | Out-File -Encoding ascii lab/results/pd_dev2.done
