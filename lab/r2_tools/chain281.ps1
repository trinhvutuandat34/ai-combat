# chain281 = P1A full dev (lab/FINALS_PLAN.md 11-22 "P1A TURN-IN FIX"; rules registered before any candidate game).
# B: butterfly rc2_dev_opps x p1a_dev4_seeds, sides alternate, --fast. M: p1a_mirror_opps x p1a_dev_seeds --both, scans.
# Log lab/results/p1a.log ; marker lab/results/p1a_dev.done
param([int]$Workers = 8, [string[]]$Trees = @("my_agents/_sweep/finals/rc3/rc3_b2b9.yaml", "my_agents/_sweep/finals/p1a/p1a_ti0.yaml", "my_agents/_sweep/finals/p1a/p1a_ti15.yaml"))
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$k = "lab/_chk"
"p1a dev (chain281) start $(Get-Date) trees $($Trees -join ' ')" | Add-Content lab/results/p1a.log
$rc = 0
& $py lab/league.py --scenario butterfly --workers $Workers --fast --opps $k/rc2_dev_opps.txt --seeds $k/p1a_dev4_seeds.txt --out lab/results/p1ad.jsonl @Trees *> lab/results/p1ad.log; $rc += $LASTEXITCODE
"B dev done $(Get-Date) exit $rc" | Add-Content lab/results/p1a.log
& $py lab/league.py --scenario butterfly --both --workers $Workers --opps $k/p1a_mirror_opps.txt --seeds $k/p1a_dev_seeds.txt --out lab/results/p1am.jsonl @Trees *> lab/results/p1am.log; $rc += $LASTEXITCODE
"M dev done $(Get-Date) exit sum $rc" | Add-Content lab/results/p1a.log
"exit $rc" | Out-File -Encoding ascii lab/results/p1a_dev.done
