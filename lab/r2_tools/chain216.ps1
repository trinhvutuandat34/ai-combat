# R4 cycle 50 V50 (lab/R4_PLAN.md 11-15 21:05, pre-registered): c50_g13 x vbroad5 c1 + c3 keys (1,328), candidate rows
# only -> lab/results/c50_vb5.jsonl. Log lab/results/r4c50.log ; marker lab/results/r4c50v.done
param([int]$Workers = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
"V start $(Get-Date) workers $Workers" | Out-File -Encoding ascii lab/results/r4c50.log
& $py lab/league.py --fast --scenario back_to_back --workers $Workers --out lab/results/c50_vb5.jsonl --cells lab/_chk/c50_vb5c13_cells.txt my_agents/_sweep/r4/c50_g13.yaml *> lab/results/r4c50_v.log
"V done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c50.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c50v.done
