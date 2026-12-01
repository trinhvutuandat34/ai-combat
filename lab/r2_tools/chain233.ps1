# R4 cycle 54 (lab/R4_PLAN.md 11-16 13:20): V = c54_sk35rgh (stack with the anti-runner part armed only once we have been
# hit), S = c53_sk35rg12 (stack), P = c42_dl (pick). Starts after the N2 safety net (marker r4c53n.done). All fast.
#   1 V on the 140 T53 keys where S differs from P            -> lab/results/t53_attr.jsonl
#   2 V on 60 random T53 keys where S == P (expect V == P)     -> lab/results/t53_attr.jsonl
#   3 V on the N2 keys where S differs from P (n2score --cells) -> lab/results/n2_attr.jsonl
#   4 V + S on the runner pool run1 x run_s4b (192 keys)       -> lab/results/c54_run.jsonl
#   5 P + V + S on run1 x FRESH seeds lab/_chk/run_s4c.txt     -> lab/results/c54_run.jsonl
#   6 attribution: c52_sk35, c53_rg12 alone on the 140 keys    -> lab/results/t53_attr.jsonl
#   7 c52_sk35, c53_rg12 alone on the N2 changed keys          -> lab/results/n2_attr.jsonl
# Log lab/results/r4c54.log ; step markers in the log ; final marker lab/results/r4c54.done
param([int]$Workers = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$sw = "my_agents/_sweep/r4"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
"chain233 waiting $(Get-Date) workers $Workers" | Add-Content lab/results/r4c54.log
while (-not (Test-Path lab/results/r4c53n.done)) { Start-Sleep -Seconds 15 }
$bb = "--fast", "--scenario", "back_to_back", "--workers", "$Workers"
"start $(Get-Date)" | Add-Content lab/results/r4c54.log
& $py lab/league.py @bb --out lab/results/t53_attr.jsonl --cells lab/_chk/t53_attr_cells.txt "$sw/c54_sk35rgh.yaml" *> lab/results/r4c54_1.log
"1 V T53 changed done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c54.log
& $py lab/league.py @bb --out lab/results/t53_attr.jsonl --cells lab/_chk/t53_same60_cells.txt "$sw/c54_sk35rgh.yaml" *> lab/results/r4c54_2.log
"2 V T53 same60 done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c54.log
& $py lab/r2_tools/n2score.py lab/results/n2.jsonl c53_sk35rg12 --cells lab/_chk/n2_chg_cells.txt *> lab/results/r4c54_n2score.log
& $py lab/league.py @bb --out lab/results/n2_attr.jsonl --cells lab/_chk/n2_chg_cells.txt "$sw/c54_sk35rgh.yaml" *> lab/results/r4c54_3.log
"3 V N2 changed done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c54.log
& $py lab/league.py @bb --out lab/results/c54_run.jsonl --cells lab/_chk/run_s4b_cells.txt "$sw/c54_sk35rgh.yaml" "$sw/c53_sk35rg12.yaml" *> lab/results/r4c54_4.log
"4 runner s4b done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c54.log
& $py lab/league.py @bb --out lab/results/c54_run.jsonl --opps lab/archetypes/run1.txt --seeds lab/_chk/run_s4c.txt "$sw/c42_dl.yaml" "$sw/c54_sk35rgh.yaml" "$sw/c53_sk35rg12.yaml" *> lab/results/r4c54_5.log
"5 runner fresh s4c done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c54.log
& $py lab/league.py @bb --out lab/results/t53_attr.jsonl --cells lab/_chk/t53_attr_cells.txt "$sw/c52_sk35.yaml" "$sw/c53_rg12.yaml" *> lab/results/r4c54_6.log
"6 attribution T53 done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c54.log
& $py lab/league.py @bb --out lab/results/n2_attr.jsonl --cells lab/_chk/n2_chg_cells.txt "$sw/c52_sk35.yaml" "$sw/c53_rg12.yaml" *> lab/results/r4c54_7.log
"7 attribution N2 done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c54.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c54.done
