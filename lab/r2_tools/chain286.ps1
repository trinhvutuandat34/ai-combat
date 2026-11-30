# chain286 = RX2 latched off-nose zenith recovery DEV (lab/FINALS_PLAN.md 11-22 22:30 "RX2"; rules registered before any game).
# neutral_duel x rx_dev_opps (55) x rx2_dev_seeds (6 fresh), sides alternate, --fast: rc3_b2b9 + rx_upbL.
# Score: lab/results/p1a_study/rx2score.py. Log lab/results/rx2.log ; marker lab/results/rx2_dev.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$k = "lab/_chk"
$t = "my_agents/_sweep/finals/rc3/rc3_b2b9.yaml", "my_agents/_sweep/finals/rx/rx_upbL.yaml"
"rx2 dev (chain286) start $(Get-Date)" | Add-Content lab/results/rx2.log
& $py lab/league.py --scenario neutral_duel --workers $Workers --fast --opps $k/rx_dev_opps.txt --seeds $k/rx2_dev_seeds.txt --out lab/results/rx2d.jsonl @t *> lab/results/rx2d.log
$rc = $LASTEXITCODE
"rx2 dev done $(Get-Date) exit $rc" | Add-Content lab/results/rx2.log
"exit $rc" | Out-File -Encoding ascii lab/results/rx2_dev.done
