# chain311 = P2B DEV (FINALS_PLAN 11-24 13:14 "P2B DEV"; = scratchpad p2bd.cmd): os1f_xp19 + p2b_l7, D1 sa1 x p2b_dev_sa_seeds (n 56 / tree), D2 scan2 x p2b_dev_seeds (n 416 / tree), back_to_back, --fast, 3 workers. Status lab/results/p2bd_status.txt
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
$B = "my_agents/_sweep/finals/os1/os1f_xp19.yaml"; $C = "my_agents/_sweep/finals/p2/p2b_l7.yaml"
# start when the PD probe runner (chain309) has ended and freed its 3 workers
while (-not (Test-Path lab/results/pdp_probe.done)) { Start-Sleep -Seconds 30 }
& $py lab/league.py --out lab/results/p2bd_sa.jsonl --opps lab/_chk/sa1_pool.txt --seeds lab/_chk/p2b_dev_sa_seeds.txt --scenario back_to_back --fast --workers 3 $B $C *> lab/results/p2bd_sa.log
"D1 exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/p2bd_status.txt
& $py lab/league.py --out lab/results/p2bd_broad.jsonl --opps lab/archetypes/scan2.txt --seeds lab/_chk/p2b_dev_seeds.txt --scenario back_to_back --fast --workers 3 $B $C *> lab/results/p2bd_broad.log
"D2 exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/p2bd_status.txt
