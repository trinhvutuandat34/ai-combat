# Finals neutral deck-guard DEV (lab/FINALS_PLAN.md 11-19 R2): c57 + dk_a15 + dk_alt, neutral --both --fast on
# lab/_chk/pd_opps.txt (42) x lab/_chk/dk_dev.txt (4). Log lab/results/dk.log ; marker lab/results/dk_dev.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$d = "my_agents/_sweep/finals"
"dk dev start $(Get-Date)" | Add-Content lab/results/dk.log
& $py lab/league.py --scenario neutral_duel --both --fast --opps lab/_chk/pd_opps.txt --seeds lab/_chk/dk_dev.txt --workers $Workers --out lab/results/dk_dev.jsonl "$d/c57_nostab.yaml" "$d/dk/dk_a15.yaml" "$d/dk/dk_alt.yaml" *> lab/results/dk_dev_g.log
"dk dev done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/dk.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/dk_dev.done
