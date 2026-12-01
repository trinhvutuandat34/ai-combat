# R4 cycle 51 runner exploration (lab/R4_PLAN.md 11-15 22:10; no verdict): dl2dn / c51_rdg / c51_rdgh x run1 x run_s4a,
# non-fast (pass scan) -> lab/results/c51_run.jsonl. Log lab/results/r4c51.log ; marker lab/results/r4c51x.done
param([int]$Workers = 3)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
"explore start $(Get-Date) workers $Workers" | Out-File -Encoding ascii lab/results/r4c51.log
& $py lab/league.py --scenario back_to_back --workers $Workers --out lab/results/c51_run.jsonl --opps lab/archetypes/run1.txt --seeds lab/_chk/run_s4a.txt my_agents/_sweep/r4/c23_dl2dn.yaml my_agents/_sweep/r4/c51_rdg.yaml my_agents/_sweep/r4/c51_rdgh.yaml *> lab/results/r4c51_x.log
"explore done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c51.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c51x.done
