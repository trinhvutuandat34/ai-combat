# chain285 = RX neutral off-nose deck recovery DEV (lab/FINALS_PLAN.md 11-22 19:20 "RX"; rules registered before any game).
# neutral_duel x rx_dev_opps (55) x rx_dev_seeds (6), sides alternate, --fast: rc3_b2b9 + rx_up + rx_upu.
# Score: lab/results/p1a_study/rxscore.py. Log lab/results/rx.log ; marker lab/results/rx_dev.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$k = "lab/_chk"
$t = "my_agents/_sweep/finals/rc3/rc3_b2b9.yaml", "my_agents/_sweep/finals/rx/rx_up.yaml", "my_agents/_sweep/finals/rx/rx_upu.yaml"
"rx dev (chain285) start $(Get-Date)" | Add-Content lab/results/rx.log
& $py lab/league.py --scenario neutral_duel --workers $Workers --fast --opps $k/rx_dev_opps.txt --seeds $k/rx_dev_seeds.txt --out lab/results/rxd.jsonl @t *> lab/results/rxd.log
$rc = $LASTEXITCODE
"rx dev done $(Get-Date) exit $rc" | Add-Content lab/results/rx.log
"exit $rc" | Out-File -Encoding ascii lab/results/rx_dev.done
