# chain280 = BUTTERFLY PASS 2 probe + dev (lab/FINALS_PLAN.md 11-22 "BUTTERFLY PASS 2"; rules registered before any game).
# Probe: A11 extend-low reversers x bf2_probe_seeds --both, scans on (rc3_b2b9 + bf2_fdlo / bf2_rdcap / bf2_capfd).
# Dev: rc2_dev_opps x bf2_dev_seeds, sides alternate, --fast. Log lab/results/bf2.log ; marker lab/results/bf2_pd.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$t = @("my_agents/_sweep/finals/rc3/rc3_b2b9.yaml", "my_agents/_sweep/finals/bf2/bf2_fdlo.yaml",
       "my_agents/_sweep/finals/bf2/bf2_rdcap.yaml", "my_agents/_sweep/finals/bf2/bf2_capfd.yaml")
$k = "lab/_chk"
"bf2 probe+dev (chain280) start $(Get-Date)" | Add-Content lab/results/bf2.log
$rc = 0
& $py lab/league.py --scenario butterfly --both --workers $Workers --opps $k/bf2_probe_opps2.txt --seeds $k/bf2_probe_seeds.txt --out lab/results/bf2p.jsonl @t *> lab/results/bf2p.log; $rc += $LASTEXITCODE
"probe done $(Get-Date) exit $rc" | Add-Content lab/results/bf2.log
& $py lab/league.py --scenario butterfly --workers $Workers --fast --opps $k/rc2_dev_opps.txt --seeds $k/bf2_dev_seeds.txt --out lab/results/bf2d.jsonl @t *> lab/results/bf2d.log; $rc += $LASTEXITCODE
"dev done $(Get-Date) exit sum $rc" | Add-Content lab/results/bf2.log
"exit $rc" | Out-File -Encoding ascii lab/results/bf2_pd.done
