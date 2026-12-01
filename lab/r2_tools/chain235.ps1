# R4 cycle 55 screen (lab/R4_PLAN.md 11-16 15:36): c55_u100 / c55_u200 / c55_ua200 on lab/_chk/c52_x_cells.txt (72 keys,
# non-fast; base rows c52_sk35 already in lab/results/c52_x.jsonl), then RESUME check E (V on lab/_chk/e54_cells.txt,
# fast -> lab/results/e54.jsonl; league.py skips the rows it has). Log lab/results/r4c55.log ; markers r4c55s.done, r4e54.done
param([int]$Workers = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$sw = "my_agents/_sweep/r4"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
"screen start $(Get-Date) workers $Workers" | Add-Content lab/results/r4c55.log
& $py lab/league.py --scenario back_to_back --workers $Workers --out lab/results/c52_x.jsonl --cells lab/_chk/c52_x_cells.txt "$sw/c55_u100.yaml" "$sw/c55_u200.yaml" "$sw/c55_ua200.yaml" *> lab/results/r4c55_s.log
"screen done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c55.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c55s.done
"E resume $(Get-Date)" | Add-Content lab/results/r4e54.log
& $py lab/league.py --fast --scenario back_to_back --workers $Workers --out lab/results/e54.jsonl --cells lab/_chk/e54_cells.txt "$sw/c54_sk35rgh.yaml" *> lab/results/r4e54_2.log
"E done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4e54.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4e54.done
