# R4 cycle 51 T51 part 1 (lab/R4_PLAN.md 11-16 02:58, pre-registered blind adoption test): c23_dl2dn + c51_rdgh on
# test3 x lab/_chk/t51_nc2.txt (2 fresh seeds each for c0 / c1 / c3), fast -> lab/results/t51.jsonl (2,016 games).
# The c2 part (lab/_chk/t51_c2.txt) is launched separately once the cycle 42 verdict fixes the c2 branch.
# Log lab/results/r4t51.log ; marker lab/results/r4t51a.done
param([int]$Workers = 3)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
"T51 part 1 start $(Get-Date) workers $Workers" | Out-File -Encoding ascii lab/results/r4t51.log
& $py lab/league.py --fast --scenario back_to_back --workers $Workers --out lab/results/t51.jsonl --opps lab/archetypes/test3.txt --seeds lab/_chk/t51_nc2.txt my_agents/_sweep/r4/c23_dl2dn.yaml my_agents/_sweep/r4/c51_rdgh.yaml *> lab/results/r4t51_a.log
"T51 part 1 done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4t51.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4t51a.done
