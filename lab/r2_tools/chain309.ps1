# chain309 = PD design probe (FINALS_PLAN 11-24 PD): os1f_xp19 + 6 pdef variants on lab/_chk/pd_probe_cells.txt (56 cells). 3 workers. Marker lab/results/pdp_probe.done
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
& $py lab/league.py --out lab/results/pdp_probe.jsonl --cells lab/_chk/pd_probe_cells.txt --fast --workers 3 my_agents/_sweep/finals/os1/os1f_xp19.yaml my_agents/_sweep/finals/pd/pd_a5.yaml my_agents/_sweep/finals/pd/pd_a5s20.yaml my_agents/_sweep/finals/pd/pd_pa10.yaml my_agents/_sweep/finals/pd/pd_ga35.yaml my_agents/_sweep/finals/pd/pd_sg23.yaml my_agents/_sweep/finals/pd/pd_ld10.yaml *> lab/results/pdp_probe.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/pdp_probe.done
