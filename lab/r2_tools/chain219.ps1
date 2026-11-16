# R4 cycle 50 mechanism measurement after the V50 FAIL (lab/R4_PLAN.md 11-16 01:42): c23_dl2dn + c50_g13 on 80 UNSELECTED
# V50 keys (random 50), non-fast for the pass scan -> lab/results/c50_p1.jsonl ; marker lab/results/r4c50p.done
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/league.py --scenario back_to_back --workers 3 --out lab/results/c50_p1.jsonl --cells lab/_chk/c50_p1_cells.txt my_agents/_sweep/r4/c23_dl2dn.yaml my_agents/_sweep/r4/c50_g13.yaml *> lab/results/r4c50_p.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c50p.done
