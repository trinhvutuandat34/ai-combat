# Finals perch-attack dive-runner DEV (lab/FINALS_PLAN.md 11-19 R4): c57 + rd_c100 + rd_b45 + rd_nod, perch_offense
# --side blue (we attack) --fast on lab/_chk/pd_opps.txt (42) x lab/_chk/rd_dev_seeds.txt (4). Log lab/results/rd.log ;
# marker lab/results/rd_dev.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$d = "my_agents/_sweep/finals"
"rd dev start $(Get-Date)" | Add-Content lab/results/rd.log
& $py lab/league.py --scenario perch_offense --side blue --fast --opps lab/_chk/pd_opps.txt --seeds lab/_chk/rd_dev_seeds.txt --workers $Workers --out lab/results/rd_dev.jsonl "$d/c57_nostab.yaml" "$d/rd/rd_c100.yaml" "$d/rd/rd_b45.yaml" "$d/rd/rd_nod.yaml" *> lab/results/rd_dev_g.log
"rd dev done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/rd.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/rd_dev.done
