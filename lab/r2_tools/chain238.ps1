# R4 cycle 55 BLIND NI (lab/R4_PLAN.md 11-16 15:36 rule T): c55_ua300urgh (final V + the lever) on the 800 check-E keys,
# fast -> lab/results/e55.jsonl; base = V rows in lab/results/e54.jsonl. Starts after check E (marker r4e54.done).
# Log lab/results/r4c55.log ; marker lab/results/r4c55t.done
param([int]$Workers = 4, [string]$Cand = "c55_ua300urgh")
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
"blind waiting $(Get-Date) cand $Cand workers $Workers" | Add-Content lab/results/r4c55.log
while (-not (Test-Path lab/results/r4e54.done)) { Start-Sleep -Seconds 15 }
"blind start $(Get-Date)" | Add-Content lab/results/r4c55.log
& $py lab/league.py --fast --scenario back_to_back --workers $Workers --out lab/results/e55.jsonl --cells lab/_chk/e54_cells.txt "my_agents/_sweep/r4/$Cand.yaml" *> lab/results/r4c55_t.log
"blind done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c55.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c55t.done
