# R4 extended clean check E of the final V = c54_sk35rgh (lab/R4_PLAN.md 11-16 15:20): 400 unused vbroad5 non-c2 keys
# (base rows c23_dl2dn in vbroad5.jsonl) + 400 vbroad7 c2 keys (base rows c42_dl in vbroad7.jsonl), fast
# -> lab/results/e54.jsonl. Starts after chain233 (marker r4c54.done). Log lab/results/r4e54.log ; marker r4e54.done
param([int]$Workers = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
"chain234 waiting $(Get-Date) workers $Workers" | Add-Content lab/results/r4e54.log
while (-not (Test-Path lab/results/r4c54.done)) { Start-Sleep -Seconds 15 }
"start $(Get-Date)" | Add-Content lab/results/r4e54.log
& $py lab/league.py --fast --scenario back_to_back --workers $Workers --out lab/results/e54.jsonl --cells lab/_chk/e54_cells.txt my_agents/_sweep/r4/c54_sk35rgh.yaml *> lab/results/r4e54_1.log
"E done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4e54.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4e54.done
