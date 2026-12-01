# R4 cycle 53 safety net N2 (lab/R4_PLAN.md 11-16 11:36 rule): the final stack on 600 vbroad5 non-c2 keys
# (lab/_chk/n2_cells.txt, random 55, unused by cycle 51 / 52), fast, candidate only (dl2dn rows of vbroad5.jsonl are
# the base: dl2dn == c42_dl outside c2) -> lab/results/n2.jsonl. Log lab/results/r4c53.log ; marker lab/results/r4c53n.done
param([int]$Workers = 4, [string]$Stack = "c53_sk35rg12")
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
while (-not (Test-Path lab/results/r4c53t.done)) { Start-Sleep -Seconds 30 }
"N2 start $(Get-Date) stack $Stack workers $Workers" | Add-Content lab/results/r4c53.log
& $py lab/league.py --fast --scenario back_to_back --workers $Workers --out lab/results/n2.jsonl --cells lab/_chk/n2_cells.txt "my_agents/_sweep/r4/$Stack.yaml" *> lab/results/r4c53_n.log
"N2 done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c53.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c53n.done
