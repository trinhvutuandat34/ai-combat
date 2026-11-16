# R4 cycle 51 T51 part 2 (lab/R4_PLAN.md 11-16 02:58 rule; c42 T failed 03:47 -> pick c23_dl2dn): the 2 fresh c2 seeds
# (lab/_chk/t51_c2.txt) on test3, fast, for c23_dl2dn + c51_rdgh (the T51 pair) and c44_dl + c51_4rdgh (the pair that
# counts only if cycle 44 passes) -> lab/results/t51_c2.jsonl. Log lab/results/r4t51.log ; marker lab/results/r4t51b.done
param([int]$Workers = 2)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
"T51 part 2 start $(Get-Date) workers $Workers" | Add-Content lab/results/r4t51.log
& $py lab/league.py --fast --scenario back_to_back --workers $Workers --out lab/results/t51_c2.jsonl --opps lab/archetypes/test3.txt --seeds lab/_chk/t51_c2.txt my_agents/_sweep/r4/c23_dl2dn.yaml my_agents/_sweep/r4/c51_rdgh.yaml my_agents/_sweep/r4/c44_dl.yaml my_agents/_sweep/r4/c51_4rdgh.yaml *> lab/results/r4t51_b.log
"T51 part 2 done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4t51.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4t51b.done
