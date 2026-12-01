# R4 cycle 53 BLIND non-inferiority run of the final stack (lab/R4_PLAN.md 11-16 10:30 rule): c53_sk35rg12 on test3 x
# the 8 T51 seeds (lab/_chk/t53_cells.txt = the exact keys of the existing base rows), fast -> lab/results/t53.jsonl (1,344 games).
# Base rows already exist: c23_dl2dn (c0 / c1 / c3, t51.jsonl; identical branches to c42_dl) and c42_dl (c2, t51_c2.jsonl).
# Log lab/results/r4c53.log ; marker lab/results/r4c53t.done
param([int]$Workers = 2, [string]$Stack = "c53_sk35rg12")
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
"blind stack start $(Get-Date) stack $Stack workers $Workers" | Add-Content lab/results/r4c53.log
& $py lab/league.py --fast --scenario back_to_back --workers $Workers --out lab/results/t53.jsonl --cells lab/_chk/t53_cells.txt "my_agents/_sweep/r4/$Stack.yaml" *> lab/results/r4c53_t.log
"blind stack done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c53.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c53t.done
