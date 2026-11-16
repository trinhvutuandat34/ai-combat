# R4 cycle 53 follow-ups (lab/R4_PLAN.md 11-16 13:10), start after the N2 safety net (marker r4c53n.done):
#   1 stack c53_sk35rg12 on the runner pool run1 x run_s4b (192 keys, base rows in c51_conf.jsonl), non-fast -> lab/results/c51_conf.jsonl
#   2 attribution: c52_sk35 and c53_rg12 alone on the 140 T53 keys where the stack differs from the pick
#     (lab/_chk/t53_attr_cells.txt), fast -> lab/results/t53_attr.jsonl
# Log lab/results/r4c53.log ; marker lab/results/r4c53a.done
param([int]$Workers = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
while (-not (Test-Path lab/results/r4c53n.done)) { Start-Sleep -Seconds 20 }
"followups start $(Get-Date) workers $Workers" | Add-Content lab/results/r4c53.log
& $py lab/league.py --scenario back_to_back --workers $Workers --out lab/results/c51_conf.jsonl --cells lab/_chk/run_s4b_cells.txt my_agents/_sweep/r4/c53_sk35rg12.yaml *> lab/results/r4c53_a.log
"stack runner pool done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c53.log
& $py lab/league.py --fast --scenario back_to_back --workers $Workers --out lab/results/t53_attr.jsonl --cells lab/_chk/t53_attr_cells.txt my_agents/_sweep/r4/c52_sk35.yaml my_agents/_sweep/r4/c53_rg12.yaml *>> lab/results/r4c53_a.log
"attribution done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c53.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c53a.done
