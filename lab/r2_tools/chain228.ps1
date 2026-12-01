# R4 cycle 53 runner check (lab/R4_PLAN.md 11-16 10:40): c53_rg12 (= c42_dl + anti-runner gate armed after 12 s) on the
# cycle 51 confirmation keys run1 x run_s4b (lab/_chk/run_s4b_cells.txt, 192) + c42_dl on its 48 c2 keys (c0 / c1 / c3
# base rows = c23_dl2dn rows already in c51_conf.jsonl), non-fast -> lab/results/c51_conf.jsonl.
# Log lab/results/r4c53.log ; marker lab/results/r4c53r.done
param([int]$Workers = 2)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
"runner check start $(Get-Date) workers $Workers" | Out-File -Encoding ascii lab/results/r4c53.log
& $py lab/league.py --scenario back_to_back --workers $Workers --out lab/results/c51_conf.jsonl --cells lab/_chk/run_s4b_cells.txt my_agents/_sweep/r4/c53_rg12.yaml *> lab/results/r4c53_r.log
& $py lab/league.py --scenario back_to_back --workers $Workers --out lab/results/c51_conf.jsonl --cells lab/_chk/run_s4b_c2_cells.txt my_agents/_sweep/r4/c42_dl.yaml *>> lab/results/r4c53_r.log
"runner check done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c53.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c53r.done
